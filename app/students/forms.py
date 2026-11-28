from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, DateField, SelectField, IntegerField
from wtforms.validators import DataRequired, Optional, Length, Email, NumberRange
from datetime import date


class StudentProfileForm(FlaskForm):
    roll_number = StringField("Roll Number", validators=[DataRequired(), Length(max=50)])
    department = StringField("Department", validators=[Optional(), Length(max=100)])
    year = SelectField("Year", choices=[(1, "1st Year"), (2, "2nd Year"), (3, "3rd Year"), (4, "4th Year")], 
                      coerce=int, validators=[Optional()])
    course = StringField("Course", validators=[Optional(), Length(max=100)])
    date_of_birth = DateField("Date of Birth", validators=[Optional()])
    blood_group = SelectField("Blood Group", 
                             choices=[("", "Select"), ("A+", "A+"), ("A-", "A-"), ("B+", "B+"), 
                                     ("B-", "B-"), ("AB+", "AB+"), ("AB-", "AB-"), ("O+", "O+"), ("O-", "O-")],
                             validators=[Optional()])
    emergency_contact_name = StringField("Emergency Contact Name", validators=[Optional(), Length(max=100)])
    emergency_contact_phone = StringField("Emergency Contact Phone", validators=[Optional(), Length(max=20)])
    emergency_contact_relation = StringField("Emergency Contact Relation", validators=[Optional(), Length(max=50)])
    parent_name = StringField("Parent/Guardian Name", validators=[Optional(), Length(max=100)])
    parent_phone = StringField("Parent/Guardian Phone", validators=[Optional(), Length(max=20)])
    parent_email = StringField("Parent/Guardian Email", validators=[Optional(), Email(check_deliverability=False), Length(max=120)])
    permanent_address = TextAreaField("Permanent Address", validators=[Optional()])
    id_proof_type = SelectField("ID Proof Type", 
                               choices=[("", "Select"), ("aadhar", "Aadhar Card"), ("passport", "Passport"), 
                                       ("driving_license", "Driving License"), ("voter_id", "Voter ID")],
                               validators=[Optional()])
    id_proof_number = StringField("ID Proof Number", validators=[Optional(), Length(max=50)])
    medical_conditions = TextAreaField("Medical Conditions (if any)", validators=[Optional()])
    avatar = FileField("Profile Picture", validators=[FileAllowed(["jpg", "jpeg", "png"], "Images only!")])
    id_proof_document = FileField("ID Proof Document", validators=[FileAllowed(["pdf", "jpg", "jpeg", "png"], "PDF or Images only!")])


class RoomSearchForm(FlaskForm):
    hostel_id = SelectField("Hostel", coerce=int, validators=[Optional()])
    room_type = SelectField("Room Type", 
                           choices=[("", "All Types"), ("standard", "Standard"), ("deluxe", "Deluxe"), 
                                   ("suite", "Suite"), ("shared", "Shared")],
                           validators=[Optional()])
    min_rent = IntegerField("Min Rent (₹)", validators=[Optional(), NumberRange(min=0)])
    max_rent = IntegerField("Max Rent (₹)", validators=[Optional(), NumberRange(min=0)])


class RoomAllocationForm(FlaskForm):
    bed_id = SelectField("Select Bed", coerce=int, validators=[DataRequired()])
    start_date = DateField("Start Date", validators=[DataRequired()], default=date.today)
    end_date = DateField("End Date (Optional)", validators=[Optional()])
    allocation_notes = TextAreaField("Notes", validators=[Optional()])


class TransferRequestForm(FlaskForm):
    requested_bed_id = SelectField("Transfer To Bed", coerce=int, validators=[DataRequired()])
    reason = TextAreaField("Reason for Transfer", validators=[DataRequired(), Length(min=20, max=500)])


class TransferReviewForm(FlaskForm):
    status = SelectField("Decision", 
                        choices=[("approved", "Approve"), ("rejected", "Reject")],
                        validators=[DataRequired()])
    review_notes = TextAreaField("Review Notes", validators=[Optional(), Length(max=500)])



class OnlinePaymentForm(FlaskForm):
    """Form for students to make online fee payments."""
    amount = IntegerField("Amount to Pay (₹)", validators=[DataRequired(), NumberRange(min=1)])
    payment_method = SelectField("Payment Method", choices=[
        ("upi", "UPI (Google Pay, PhonePe, Paytm)"),
        ("card", "Credit/Debit Card"),
        ("netbanking", "Net Banking"),
        ("cash", "Pay at Office")
    ], validators=[DataRequired()])
    notes = TextAreaField("Notes (Optional)", validators=[Optional(), Length(max=500)])
