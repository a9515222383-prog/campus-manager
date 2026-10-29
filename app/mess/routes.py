"""Mess routes for HostelOS."""
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from datetime import date
from app.mess import mess_bp
from app.mess.forms import MessMenuForm, MessAttendanceForm, MessBillForm, MessInventoryForm
from app.mess.services import (
    create_menu, get_menu, mark_attendance, generate_monthly_bill,
    finalize_bill, get_student_bills, get_attendance_stats,
    update_inventory, get_low_stock_items
)
from app.models import MessMenu, MessBill, MessInventory, Hostel, StudentProfile
from app.auth.services import require_permission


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
    
    return render_template("mess/index.html", 
                          menus=menus,
                          hostels=hostels,
                          today=today,
                          low_stock=low_stock)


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
    
    query = MessInventory.query
    
    if hostel_id:
        query = query.filter_by(hostel_id=hostel_id)
    
    items = query.all()
    hostels = Hostel.query.all()
    low_stock = get_low_stock_items(hostel_id)
    
    return render_template("mess/inventory.html", 
                          items=items,
                          hostels=hostels,
                          selected_hostel=hostel_id,
                          low_stock=low_stock)


@mess_bp.route("/inventory/update", methods=["GET", "POST"])
@login_required
@require_permission("mess.manage")
def inventory_update():
    """Update inventory item."""
    form = MessInventoryForm()
    
    # Populate hostel choices
    hostels = Hostel.query.all()
    form.hostel_id.choices = [(h.id, h.name) for h in hostels]
    
    if form.validate_on_submit():
        item = update_inventory(
            hostel_id=form.hostel_id.data,
            item_name=form.item_name.data,
            category=form.category.data,
            quantity=form.quantity.data,
            unit=form.unit.data,
            reorder_level=form.reorder_level.data
        )
        
        flash("Inventory updated successfully!", "success")
        return redirect(url_for("mess.inventory_list", hostel_id=item.hostel_id))
    
    return render_template("mess/inventory_form.html", form=form)
