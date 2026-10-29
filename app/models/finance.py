"""Finance and payment models for HostelOS."""
from datetime import datetime
from app.extensions import db


class FeeStructure(db.Model):
    """Fee structure for different room types and hostels."""
    __tablename__ = "fee_structures"

    id = db.Column(db.Integer, primary_key=True)
    hostel_id = db.Column(db.Integer, db.ForeignKey("hostels.id"), nullable=False)
    room_type = db.Column(db.String(20), nullable=False)  # standard, deluxe, suite, shared
    
    # All amounts in paise (1 rupee = 100 paise)
    monthly_rent = db.Column(db.Integer, nullable=False, default=0)
    security_deposit = db.Column(db.Integer, nullable=False, default=0)
    admission_fee = db.Column(db.Integer, nullable=False, default=0)
    maintenance_fee = db.Column(db.Integer, nullable=False, default=0)
    
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    effective_from = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    effective_to = db.Column(db.DateTime, nullable=True)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    hostel = db.relationship("Hostel", backref="fee_structures")
    
    def __repr__(self):
        return f"<FeeStructure {self.hostel.name} - {self.room_type}>"
    
    @property
    def total_admission_cost(self):
        """Total one-time cost for admission."""
        return self.security_deposit + self.admission_fee


class Invoice(db.Model):
    """Invoice for hostel fees and charges."""
    __tablename__ = "invoices"

    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(50), unique=True, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)
    
    # Invoice details
    invoice_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=False)
    
    # Amounts in paise
    subtotal = db.Column(db.Integer, nullable=False, default=0)
    tax_amount = db.Column(db.Integer, nullable=False, default=0)
    total_amount = db.Column(db.Integer, nullable=False, default=0)
    paid_amount = db.Column(db.Integer, nullable=False, default=0)
    
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending, paid, partial, overdue, cancelled
    
    notes = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student = db.relationship("StudentProfile", backref="invoices")
    line_items = db.relationship("InvoiceLineItem", backref="invoice", lazy=True, cascade="all, delete-orphan")
    payments = db.relationship("Payment", backref="invoice", lazy=True)
    
    def __repr__(self):
        return f"<Invoice {self.invoice_number}>"
    
    @property
    def balance_due(self):
        """Remaining amount to be paid."""
        return self.total_amount - self.paid_amount
    
    @property
    def is_overdue(self):
        """Check if invoice is overdue."""
        return self.due_date < datetime.utcnow() and self.status != "paid"


class InvoiceLineItem(db.Model):
    """Line items in an invoice."""
    __tablename__ = "invoice_line_items"

    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey("invoices.id"), nullable=False)
    
    description = db.Column(db.String(200), nullable=False)
    item_type = db.Column(db.String(50), nullable=False)  # rent, deposit, admission, maintenance, mess, other
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Integer, nullable=False)  # in paise
    amount = db.Column(db.Integer, nullable=False)  # in paise
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<InvoiceLineItem {self.description}>"


class Payment(db.Model):
    """Payment records for invoices."""
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    payment_number = db.Column(db.String(50), unique=True, nullable=False)
    invoice_id = db.Column(db.Integer, db.ForeignKey("invoices.id"), nullable=False)
    
    payment_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    amount = db.Column(db.Integer, nullable=False)  # in paise
    
    payment_method = db.Column(db.String(50), nullable=False)  # cash, card, upi, netbanking, cheque
    transaction_id = db.Column(db.String(100), nullable=True)
    
    received_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    
    notes = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    receiver = db.relationship("User", backref="received_payments")
    
    def __repr__(self):
        return f"<Payment {self.payment_number}>"
