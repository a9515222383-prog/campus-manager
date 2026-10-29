"""Finance forms for HostelOS."""
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, DateField, SelectField, TextAreaField, HiddenField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class InvoiceForm(FlaskForm):
    """Form for creating invoices."""
    student_id = SelectField("Student", coerce=int, validators=[DataRequired()])
    due_date = DateField("Due Date", validators=[DataRequired()])
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=500)])


class InvoiceLineItemForm(FlaskForm):
    """Form for adding line items to invoice."""
    description = StringField("Description", validators=[DataRequired(), Length(max=200)])
    item_type = SelectField("Type", choices=[
        ("rent", "Room Rent"),
        ("deposit", "Security Deposit"),
        ("admission", "Admission Fee"),
        ("maintenance", "Maintenance Fee"),
        ("mess", "Mess Charges"),
        ("other", "Other")
    ], validators=[DataRequired()])
    quantity = IntegerField("Quantity", validators=[DataRequired(), NumberRange(min=1)], default=1)
    unit_price = IntegerField("Unit Price (₹)", validators=[DataRequired(), NumberRange(min=0)])


class PaymentForm(FlaskForm):
    """Form for recording payments."""
    invoice_id = HiddenField("Invoice ID", validators=[DataRequired()])
    amount = IntegerField("Amount (₹)", validators=[DataRequired(), NumberRange(min=1)])
    payment_method = SelectField("Payment Method", choices=[
        ("cash", "Cash"),
        ("card", "Debit/Credit Card"),
        ("upi", "UPI"),
        ("netbanking", "Net Banking"),
        ("cheque", "Cheque")
    ], validators=[DataRequired()])
    transaction_id = StringField("Transaction ID / Cheque No.", validators=[Optional(), Length(max=100)])
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=500)])


class FeeStructureForm(FlaskForm):
    """Form for managing fee structures."""
    hostel_id = SelectField("Hostel", coerce=int, validators=[DataRequired()])
    room_type = SelectField("Room Type", choices=[
        ("standard", "Standard"),
        ("deluxe", "Deluxe"),
        ("suite", "Suite"),
        ("shared", "Shared")
    ], validators=[DataRequired()])
    monthly_rent = IntegerField("Monthly Rent (₹)", validators=[DataRequired(), NumberRange(min=0)])
    security_deposit = IntegerField("Security Deposit (₹)", validators=[DataRequired(), NumberRange(min=0)])
    admission_fee = IntegerField("Admission Fee (₹)", validators=[DataRequired(), NumberRange(min=0)])
    maintenance_fee = IntegerField("Maintenance Fee (₹)", validators=[DataRequired(), NumberRange(min=0)])
    effective_from = DateField("Effective From", validators=[DataRequired()])
