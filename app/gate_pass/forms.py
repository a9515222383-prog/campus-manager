from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, DateTimeField, SelectField
from wtforms.validators import DataRequired, Length, Optional
from datetime import datetime


class GatePassRequestForm(FlaskForm):
    purpose = SelectField("Purpose", 
                         choices=[
                             ("home_visit", "Home Visit"),
                             ("medical", "Medical"),
                             ("academic", "Academic"),
                             ("personal", "Personal"),
                             ("emergency", "Emergency")
                         ],
                         validators=[DataRequired()])
    destination = StringField("Destination", validators=[DataRequired(), Length(max=200)])
    departure_date = DateTimeField("Departure Date & Time", 
                                  validators=[DataRequired()],
                                  format='%Y-%m-%d %H:%M')
    expected_return_date = DateTimeField("Expected Return Date & Time", 
                                        validators=[DataRequired()],
                                        format='%Y-%m-%d %H:%M')
    emergency_contact = StringField("Emergency Contact Number", validators=[Optional(), Length(max=20)])
    remarks = TextAreaField("Additional Remarks", validators=[Optional(), Length(max=500)])


class GatePassReviewForm(FlaskForm):
    status = SelectField("Decision",
                        choices=[("approved", "Approve"), ("rejected", "Reject")],
                        validators=[DataRequired()])
    review_notes = TextAreaField("Review Notes", validators=[Optional(), Length(max=500)])


class QRScanForm(FlaskForm):
    qr_code = StringField("QR Code or OTP", validators=[DataRequired(), Length(min=6, max=64)])
