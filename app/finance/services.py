"""Finance service layer for HostelOS."""
from datetime import datetime, timedelta
from flask_login import current_user
from app.extensions import db
from app.models import Invoice, InvoiceLineItem, Payment, FeeStructure, StudentProfile


def generate_invoice_number():
    """Generate unique invoice number."""
    last_invoice = Invoice.query.order_by(Invoice.id.desc()).first()
    if last_invoice:
        last_num = int(last_invoice.invoice_number.split("-")[1])
        new_num = last_num + 1
    else:
        new_num = 1
    return f"INV-{new_num:06d}"


def generate_payment_number():
    """Generate unique payment number."""
    last_payment = Payment.query.order_by(Payment.id.desc()).first()
    if last_payment:
        last_num = int(last_payment.payment_number.split("-")[1])
        new_num = last_num + 1
    else:
        new_num = 1
    return f"PAY-{new_num:06d}"


def create_invoice(student_id, due_date, line_items, notes=None):
    """
    Create a new invoice with line items.
    
    Args:
        student_id: Student profile ID
        due_date: Due date for payment
        line_items: List of dicts with description, item_type, quantity, unit_price
        notes: Optional notes
    
    Returns:
        Invoice object
    """
    invoice = Invoice(
        invoice_number=generate_invoice_number(),
        student_id=student_id,
        due_date=due_date,
        notes=notes
    )
    
    subtotal = 0
    for item in line_items:
        amount = item["quantity"] * item["unit_price"] * 100  # Convert to paise
        line_item = InvoiceLineItem(
            description=item["description"],
            item_type=item["item_type"],
            quantity=item["quantity"],
            unit_price=item["unit_price"] * 100,  # Convert to paise
            amount=amount
        )
        invoice.line_items.append(line_item)
        subtotal += amount
    
    invoice.subtotal = subtotal
    invoice.total_amount = subtotal
    
    db.session.add(invoice)
    db.session.commit()
    
    return invoice


def record_payment(invoice_id, amount, payment_method, transaction_id=None, notes=None):
    """
    Record a payment against an invoice.
    
    Args:
        invoice_id: Invoice ID
        amount: Payment amount in rupees
        payment_method: Payment method
        transaction_id: Optional transaction reference
        notes: Optional notes
    
    Returns:
        Payment object
    """
    invoice = Invoice.query.get_or_404(invoice_id)
    
    # Convert amount to paise
    amount_paise = amount * 100
    
    payment = Payment(
        payment_number=generate_payment_number(),
        invoice_id=invoice_id,
        amount=amount_paise,
        payment_method=payment_method,
        transaction_id=transaction_id,
        received_by=current_user.id,
        notes=notes
    )
    
    # Update invoice paid amount
    invoice.paid_amount += amount_paise
    
    # Update invoice status
    if invoice.paid_amount >= invoice.total_amount:
        invoice.status = "paid"
    elif invoice.paid_amount > 0:
        invoice.status = "partial"
    
    db.session.add(payment)
    db.session.commit()
    
    return payment


def get_student_invoices(student_id, status=None):
    """Get invoices for a student with optional status filter."""
    query = Invoice.query.filter_by(student_id=student_id)
    
    if status:
        query = query.filter_by(status=status)
    
    return query.order_by(Invoice.invoice_date.desc()).all()


def get_pending_invoices():
    """Get all pending and overdue invoices."""
    return Invoice.query.filter(
        Invoice.status.in_(["pending", "partial"])
    ).order_by(Invoice.due_date.asc()).all()


def mark_overdue_invoices():
    """Mark invoices as overdue if past due date. Should be run by scheduler."""
    today = datetime.utcnow()
    
    invoices = Invoice.query.filter(
        Invoice.status.in_(["pending", "partial"]),
        Invoice.due_date < today
    ).all()
    
    count = 0
    for invoice in invoices:
        invoice.status = "overdue"
        count += 1
    
    if count > 0:
        db.session.commit()
    
    return count


def get_invoice_stats(student_id=None):
    """Get invoice statistics."""
    query = Invoice.query
    
    if student_id:
        query = query.filter_by(student_id=student_id)
    
    total = query.count()
    pending = query.filter_by(status="pending").count()
    paid = query.filter_by(status="paid").count()
    overdue = query.filter_by(status="overdue").count()
    
    return {
        "total": total,
        "pending": pending,
        "paid": paid,
        "overdue": overdue
    }


def create_fee_structure(hostel_id, room_type, monthly_rent, security_deposit, 
                        admission_fee, maintenance_fee, effective_from):
    """Create or update fee structure."""
    # Deactivate previous fee structure for same hostel/room type
    previous = FeeStructure.query.filter_by(
        hostel_id=hostel_id,
        room_type=room_type,
        is_active=True
    ).first()
    
    if previous:
        previous.is_active = False
        previous.effective_to = effective_from
    
    # Create new fee structure (convert to paise)
    fee_structure = FeeStructure(
        hostel_id=hostel_id,
        room_type=room_type,
        monthly_rent=monthly_rent * 100,
        security_deposit=security_deposit * 100,
        admission_fee=admission_fee * 100,
        maintenance_fee=maintenance_fee * 100,
        effective_from=effective_from
    )
    
    db.session.add(fee_structure)
    db.session.commit()
    
    return fee_structure


def get_active_fee_structure(hostel_id, room_type):
    """Get active fee structure for hostel and room type."""
    return FeeStructure.query.filter_by(
        hostel_id=hostel_id,
        room_type=room_type,
        is_active=True
    ).first()
