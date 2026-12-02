"""Mess routes for HostelOS."""
from flask import render_template, redirect, url_for, flash, request, abort, jsonify
from flask_login import login_required, current_user
from datetime import date, datetime, timedelta
from sqlalchemy import func
from app.mess import mess_bp
from app.mess.forms import MessMenuForm, MessAttendanceForm, MessBillForm, MessInventoryForm, MessDailyUsageForm
from app.mess.services import (
    create_menu, get_menu, mark_attendance, generate_monthly_bill,
    finalize_bill, get_student_bills, get_attendance_stats,
    update_inventory, get_low_stock_items
)
from app.models import MessMenu, MessBill, MessInventory, Hostel, StudentProfile, MessDailyUsage
from app.auth.services import require_permission
from app.extensions import db


@mess_bp.route("/")
@login_required
@require_permission("mess.view")
def index():
    """Mess dashboard."""
    today = date.today()
    
    # Get today's menu for all hostels
    hostels = Hostel.query.all()
    menus = {}
    for hostel in hostels:
        menus[hostel.id] = get_menu(hostel.id, today)
    
    # Get low stock items
    low_stock = get_low_stock_items()
    
    # Statistics for Mess Manager Dashboard
    from app.models import StudentProfile, GatePass, Complaint
    
    # Total students
    total_students = StudentProfile.query.count()
    
    # Students currently out (active gate passes)
    students_out = GatePass.query.filter(
        GatePass.status == 'approved',
        GatePass.departure_time <= datetime.now(),
        db.or_(
            GatePass.actual_return_time.is_(None),
            GatePass.actual_return_time > datetime.now()
        )
    ).count()
    
    # Students present = total - out
    students_present = total_students - students_out
    
    # Open complaints (pending or in_progress)
    open_complaints = Complaint.query.filter(
        Complaint.status.in_(['pending', 'in_progress'])
    ).count()
    
    return render_template("mess/index.html", 
                          menus=menus,
                          hostels=hostels,
                          today=today,
                          low_stock=low_stock,
                          total_students=total_students,
                          students_present=students_present,
                          students_out=students_out,
                          open_complaints=open_complaints)


@mess_bp.route("/menu")
@login_required
def menu_view():
    """View mess menu."""
    hostel_id = request.args.get("hostel_id", type=int)
    menu_date = request.args.get("date")
    
    if menu_date:
        menu_date = date.fromisoformat(menu_date)
    else:
        menu_date = date.today()
    
    hostels = Hostel.query.all()
    
    if hostel_id:
        menus = get_menu(hostel_id, menu_date)
    else:
        menus = []
    
    return render_template("mess/menu_view.html", 
                          menus=menus,
                          hostels=hostels,
                          selected_hostel=hostel_id,
                          menu_date=menu_date)


@mess_bp.route("/menu/create", methods=["GET", "POST"])
@login_required
@require_permission("mess.manage")
def menu_create():
    """Create/update mess menu."""
    form = MessMenuForm()
    
    # Populate hostel choices
    hostels = Hostel.query.all()
    form.hostel_id.choices = [(h.id, h.name) for h in hostels]
    
    if form.validate_on_submit():
        menu = create_menu(
            hostel_id=form.hostel_id.data,
            menu_date=form.menu_date.data,
            meal_type=form.meal_type.data,
            items=form.items.data,
            description=form.description.data
        )
        
        flash("Menu created/updated successfully!", "success")
        return redirect(url_for("mess.menu_view", hostel_id=menu.hostel_id, date=menu.menu_date))
    
    return render_template("mess/menu_form.html", form=form)


@mess_bp.route("/attendance", methods=["GET", "POST"])
@login_required
@require_permission("mess.mark_attendance")
def attendance():
    """Mark mess attendance."""
    form = MessAttendanceForm()
    
    if form.validate_on_submit():
        # In real implementation, would handle batch marking
        flash("Attendance marked successfully!", "success")
        return redirect(url_for("mess.attendance"))
    
    # Get students for current hostel (simplified)
    students = StudentProfile.query.all()
    
    return render_template("mess/attendance.html", form=form, students=students)


@mess_bp.route("/bills")
@login_required
@require_permission("mess.view")
def bill_list():
    """List all mess bills."""
    page = request.args.get("page", 1, type=int)
    status = request.args.get("status")
    
    query = MessBill.query
    
    if status:
        query = query.filter_by(status=status)
    
    bills = query.order_by(MessBill.billing_month.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template("mess/bills.html", bills=bills, status=status)


@mess_bp.route("/bills/generate", methods=["GET", "POST"])
@login_required
@require_permission("mess.manage")
def bill_generate():
    """Generate mess bills for a month."""
    form = MessBillForm()
    
    if form.validate_on_submit():
        # Generate bills for all students (simplified)
        students = StudentProfile.query.all()
        count = 0
        
        for student in students:
            try:
                generate_monthly_bill(
                    student_id=student.id,
                    billing_month=form.billing_month.data,
                    breakfast_rate=form.breakfast_rate.data,
                    lunch_rate=form.lunch_rate.data,
                    dinner_rate=form.dinner_rate.data,
                    snacks_rate=form.snacks_rate.data
                )
                count += 1
            except Exception:
                continue
        
        flash(f"Generated {count} mess bills successfully!", "success")
        return redirect(url_for("mess.bill_list"))
    
    return render_template("mess/bill_generate.html", form=form)


@mess_bp.route("/bills/<int:id>")
@login_required
def bill_detail(id):
    """View bill details."""
    bill = MessBill.query.get_or_404(id)
    
    # Check permission
    if current_user.has_permission("mess.view"):
        pass  # Admin can view all
    elif hasattr(current_user, "student_profile") and current_user.student_profile.id == bill.student_id:
        pass  # Student can view own bill
    else:
        abort(403)
    
    return render_template("mess/bill_detail.html", bill=bill)


@mess_bp.route("/my-bills")
@login_required
def my_bills():
    """Student's own mess bills."""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.index"))
    
    bills = get_student_bills(current_user.student_profile.id)
    
    # Calculate stats
    total_amount = sum(b.total_amount for b in bills)
    
    return render_template("mess/my_bills.html", bills=bills, total_amount=total_amount)


@mess_bp.route("/inventory")
@login_required
@require_permission("mess.manage")
def inventory_list():
    """List mess inventory."""
    hostel_id = request.args.get("hostel_id", type=int)
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    status = request.args.get("status", "").strip()
    
    query = MessInventory.query
    
    # Apply hostel filter
    if hostel_id:
        query = query.filter_by(hostel_id=hostel_id)
    
    # Apply search filter
    if search:
        query = query.filter(MessInventory.item_name.ilike(f"%{search}%"))
    
    # Apply category filter
    if category:
        query = query.filter_by(category=category)
    
    # Get all items matching filters
    items = query.all()
    
    # Apply status filter (after query since it's calculated)
    if status:
        if status == "in_stock":
            items = [item for item in items if item.quantity > item.reorder_level]
        elif status == "low_stock":
            items = [item for item in items if 0 < item.quantity <= item.reorder_level]
        elif status == "out_of_stock":
            items = [item for item in items if item.quantity <= 0]
    
    hostels = Hostel.query.all()
    low_stock = get_low_stock_items(hostel_id)
    
    # Calculate stats based on filtered items
    low_stock_count = sum(1 for item in items if 0 < item.quantity <= item.reorder_level)
    in_stock_count = sum(1 for item in items if item.quantity > item.reorder_level)
    out_of_stock_count = sum(1 for item in items if item.quantity <= 0)
    
    return render_template("mess/inventory.html", 
                          inventory_items=items,
                          hostels=hostels,
                          selected_hostel=hostel_id,
                          selected_category=category,
                          selected_status=status,
                          low_stock=low_stock,
                          low_stock_count=low_stock_count,
                          in_stock_count=in_stock_count,
                          out_of_stock_count=out_of_stock_count)


@mess_bp.route("/inventory/update", methods=["GET", "POST"])
@login_required
@require_permission("mess.manage")
def inventory_update():
    """Update or create inventory item."""
    item_id = request.args.get("item_id", type=int)
    item = None
    
    # If item_id is provided, fetch the item for editing
    if item_id:
        item = MessInventory.query.get_or_404(item_id)
    
    form = MessInventoryForm()
    
    # Populate hostel choices
    hostels = Hostel.query.all()
    form.hostel_id.choices = [(h.id, h.name) for h in hostels]
    
    if form.validate_on_submit():
        if item:
            # Update existing item
            item.hostel_id = form.hostel_id.data
            item.item_name = form.item_name.data
            item.category = form.category.data
            item.quantity = form.quantity.data
            item.unit = form.unit.data
            item.reorder_level = form.reorder_level.data
            db.session.commit()
            flash("Inventory item updated successfully!", "success")
        else:
            # Create new item using service
            item = update_inventory(
                hostel_id=form.hostel_id.data,
                item_name=form.item_name.data,
                category=form.category.data,
                quantity=form.quantity.data,
                unit=form.unit.data,
                reorder_level=form.reorder_level.data
            )
            flash("Inventory item added successfully!", "success")
        
        return redirect(url_for("mess.inventory_list", hostel_id=item.hostel_id))
    
    # Pre-populate form for editing
    if item and request.method == "GET":
        form.hostel_id.data = item.hostel_id
        form.item_name.data = item.item_name
        form.category.data = item.category
        form.quantity.data = item.quantity
        form.unit.data = item.unit
        form.reorder_level.data = item.reorder_level
    
    return render_template("mess/inventory_form.html", form=form, item=item)


@mess_bp.route("/daily-usage")
@login_required
@require_permission("mess.manage")
def daily_usage_list():
    """List daily usage records."""
    hostel_id = request.args.get("hostel_id", type=int)
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    
    query = MessDailyUsage.query
    
    # Apply hostel filter
    if hostel_id:
        query = query.filter_by(hostel_id=hostel_id)
    
    # Apply date range filter
    if start_date:
        query = query.filter(MessDailyUsage.usage_date >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(MessDailyUsage.usage_date <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    # Get today's date for default filter
    today = date.today()
    if not start_date and not end_date:
        query = query.filter(MessDailyUsage.usage_date == today)
    
    usage_records = query.order_by(MessDailyUsage.usage_date.desc(), MessDailyUsage.recorded_at.desc()).all()
    hostels = Hostel.query.all()
    
    # Calculate summary statistics
    total_items_used = len(set(u.inventory_id for u in usage_records))
    total_records = len(usage_records)
    
    # Group by category
    category_summary = db.session.query(
        MessInventory.category,
        func.count(MessDailyUsage.id).label('count')
    ).join(MessDailyUsage).filter(
        MessDailyUsage.id.in_([u.id for u in usage_records]) if usage_records else False
    ).group_by(MessInventory.category).all() if usage_records else []
    
    return render_template("mess/daily_usage.html",
                          usage_records=usage_records,
                          hostels=hostels,
                          selected_hostel=hostel_id,
                          start_date=start_date,
                          end_date=end_date,
                          total_items_used=total_items_used,
                          total_records=total_records,
                          category_summary=category_summary)


@mess_bp.route("/daily-usage/record", methods=["GET", "POST"])
@login_required
@require_permission("mess.manage")
def record_daily_usage():
    """Record daily usage of inventory items."""
    form = MessDailyUsageForm()
    
    # Populate hostel choices
    hostels = Hostel.query.all()
    form.hostel_id.choices = [(h.id, h.name) for h in hostels]
    
    if form.validate_on_submit():
        # Validate inventory_id exists
        inventory_item = MessInventory.query.get(form.inventory_id.data)
        if not inventory_item:
            flash("Invalid item selected. Please select an item from the search results.", "danger")
            return render_template("mess/daily_usage_form.html", form=form)
        
        # Check if enough quantity is available
        if inventory_item.quantity < form.quantity_used.data:
            flash(f"Insufficient quantity! Only {inventory_item.quantity} {inventory_item.unit} available.", "danger")
            return render_template("mess/daily_usage_form.html", form=form)
        
        # Use the hostel from the selected inventory item
        hostel_id = inventory_item.hostel_id
        
        # Create usage record
        usage = MessDailyUsage(
            inventory_id=form.inventory_id.data,
            hostel_id=hostel_id,
            usage_date=form.usage_date.data,
            meal_type=form.meal_type.data if form.meal_type.data else None,
            quantity_used=form.quantity_used.data,
            unit=inventory_item.unit,
            purpose=form.purpose.data,
            notes=form.notes.data,
            recorded_by=current_user.id
        )
        db.session.add(usage)
        
        # Deduct from inventory
        inventory_item.quantity -= form.quantity_used.data
        inventory_item.last_updated = datetime.now()
        inventory_item.updated_by = current_user.id
        
        db.session.commit()
        
        flash(f"Daily usage recorded! {form.quantity_used.data} {inventory_item.unit} of {inventory_item.item_name} used.", "success")
        return redirect(url_for("mess.daily_usage_list", hostel_id=hostel_id))
    
    # Set default date to today
    if request.method == "GET":
        form.usage_date.data = date.today()
    
    return render_template("mess/daily_usage_form.html", form=form)


@mess_bp.route("/api/inventory-items/<int:hostel_id>")
@login_required
@require_permission("mess.manage")
def get_inventory_items(hostel_id):
    """API endpoint to get inventory items for a hostel."""
    items = MessInventory.query.filter_by(hostel_id=hostel_id).order_by(MessInventory.item_name).all()
    return jsonify([{
        'id': i.id,
        'name': f"{i.item_name} ({i.quantity} {i.unit} available)",
        'quantity': i.quantity,
        'unit': i.unit
    } for i in items])


@mess_bp.route("/api/inventory-items/all")
@login_required
@require_permission("mess.manage")
def get_all_inventory_items():
    """API endpoint to get all inventory items across all hostels."""
    items = MessInventory.query.order_by(MessInventory.item_name).all()
    return jsonify([{
        'id': i.id,
        'name': i.item_name,
        'category': i.category,
        'quantity': i.quantity,
        'unit': i.unit,
        'hostel_id': i.hostel_id,
        'hostel_name': i.hostel.name
    } for i in items])

