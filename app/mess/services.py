"""Mess service layer for HostelOS."""
from datetime import datetime, date
from calendar import monthrange
from flask_login import current_user
from app.extensions import db
from app.models import MessMenu, MessAttendance, MessBill, MessInventory, StudentProfile


def create_menu(hostel_id, menu_date, meal_type, items, description=None):
    """Create or update mess menu."""
    # Check if menu exists
    menu = MessMenu.query.filter_by(
        hostel_id=hostel_id,
        menu_date=menu_date,
        meal_type=meal_type
    ).first()
    
    if menu:
        menu.items = items
        menu.description = description
        menu.updated_at = datetime.utcnow()
    else:
        menu = MessMenu(
            hostel_id=hostel_id,
            menu_date=menu_date,
            meal_type=meal_type,
            items=items,
            description=description,
            created_by=current_user.id
        )
        db.session.add(menu)
    
    db.session.commit()
    return menu


def get_menu(hostel_id, menu_date, meal_type=None):
    """Get menu for specific date and optional meal type."""
    query = MessMenu.query.filter_by(
        hostel_id=hostel_id,
        menu_date=menu_date,
        is_active=True
    )
    
    if meal_type:
        return query.filter_by(meal_type=meal_type).first()
    
    return query.all()


def mark_attendance(student_id, attendance_date, meal_type, is_present):
    """Mark mess attendance for a student."""
    # Check if attendance exists
    attendance = MessAttendance.query.filter_by(
        student_id=student_id,
        attendance_date=attendance_date,
        meal_type=meal_type
    ).first()
    
    if attendance:
        attendance.is_present = is_present
        attendance.marked_at = datetime.utcnow()
        attendance.marked_by = current_user.id
    else:
        attendance = MessAttendance(
            student_id=student_id,
            attendance_date=attendance_date,
            meal_type=meal_type,
            is_present=is_present,
            marked_by=current_user.id
        )
        db.session.add(attendance)
    
    db.session.commit()
    return attendance


def generate_monthly_bill(student_id, billing_month, breakfast_rate, lunch_rate, 
                         dinner_rate, snacks_rate):
    """Generate mess bill for a student for a specific month."""
    # Check if bill already exists
    existing = MessBill.query.filter_by(
        student_id=student_id,
        billing_month=billing_month
    ).first()
    
    if existing:
        return existing
    
    # Count meals from attendance
    _, last_day = monthrange(billing_month.year, billing_month.month)
    month_start = billing_month
    month_end = date(billing_month.year, billing_month.month, last_day)
    
    attendance = MessAttendance.query.filter(
        MessAttendance.student_id == student_id,
        MessAttendance.attendance_date >= month_start,
        MessAttendance.attendance_date <= month_end,
        MessAttendance.is_present == True
    ).all()
    
    breakfast_count = sum(1 for a in attendance if a.meal_type == "breakfast")
    lunch_count = sum(1 for a in attendance if a.meal_type == "lunch")
    dinner_count = sum(1 for a in attendance if a.meal_type == "dinner")
    snacks_count = sum(1 for a in attendance if a.meal_type == "snacks")
    
    # Create bill (convert rates to paise)
    bill = MessBill(
        student_id=student_id,
        billing_month=billing_month,
        breakfast_count=breakfast_count,
        lunch_count=lunch_count,
        dinner_count=dinner_count,
        snacks_count=snacks_count,
        breakfast_rate=breakfast_rate * 100,
        lunch_rate=lunch_rate * 100,
        dinner_rate=dinner_rate * 100,
        snacks_rate=snacks_rate * 100
    )
    
    bill.calculate_amount()
    db.session.add(bill)
    db.session.commit()
    
    return bill


def finalize_bill(bill_id):
    """Finalize a mess bill."""
    bill = MessBill.query.get_or_404(bill_id)
    
    if bill.status != "draft":
        raise ValueError("Only draft bills can be finalized")
    
    bill.status = "finalized"
    bill.finalized_at = datetime.utcnow()
    bill.finalized_by = current_user.id
    
    db.session.commit()
    return bill


def get_student_bills(student_id):
    """Get all bills for a student."""
    return MessBill.query.filter_by(student_id=student_id).order_by(
        MessBill.billing_month.desc()
    ).all()


def get_attendance_stats(student_id, month):
    """Get attendance statistics for a student for a month."""
    _, last_day = monthrange(month.year, month.month)
    month_start = date(month.year, month.month, 1)
    month_end = date(month.year, month.month, last_day)
    
    attendance = MessAttendance.query.filter(
        MessAttendance.student_id == student_id,
        MessAttendance.attendance_date >= month_start,
        MessAttendance.attendance_date <= month_end
    ).all()
    
    total = len(attendance)
    present = sum(1 for a in attendance if a.is_present)
    
    return {
        "total": total,
        "present": present,
        "absent": total - present,
        "percentage": round((present / total * 100) if total > 0 else 0, 2)
    }


def update_inventory(hostel_id, item_name, category, quantity, unit, reorder_level):
    """Create or update inventory item."""
    # Check if item exists
    item = MessInventory.query.filter_by(
        hostel_id=hostel_id,
        item_name=item_name
    ).first()
    
    if item:
        item.category = category
        item.quantity = quantity
        item.unit = unit
        item.reorder_level = reorder_level
        item.last_updated = datetime.utcnow()
        item.updated_by = current_user.id
    else:
        item = MessInventory(
            hostel_id=hostel_id,
            item_name=item_name,
            category=category,
            quantity=quantity,
            unit=unit,
            reorder_level=reorder_level,
            updated_by=current_user.id
        )
        db.session.add(item)
    
    db.session.commit()
    return item


def get_low_stock_items(hostel_id=None):
    """Get items that need reordering."""
    query = MessInventory.query.filter(
        MessInventory.quantity <= MessInventory.reorder_level
    )
    
    if hostel_id:
        query = query.filter_by(hostel_id=hostel_id)
    
    return query.all()
