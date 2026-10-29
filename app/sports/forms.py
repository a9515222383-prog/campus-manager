"""Sports forms for HostelOS."""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, IntegerField, DateField, TimeField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from datetime import date


class SportsFacilityForm(FlaskForm):
    """Form for creating/editing sports facilities."""
    name = StringField("Facility Name", validators=[DataRequired(), Length(max=100)])
    facility_type = SelectField("Type", choices=[
        ("indoor", "Indoor"),
        ("outdoor", "Outdoor")
    ], validators=[DataRequired()])
    sport_type = StringField("Sport Type", validators=[DataRequired(), Length(max=50)])
    capacity = IntegerField("Capacity", validators=[DataRequired(), NumberRange(min=1)], default=1)
    description = TextAreaField("Description", validators=[Optional(), Length(max=500)])


class SportsBookingForm(FlaskForm):
    """Form for booking sports facilities."""
    facility_id = SelectField("Facility", coerce=int, validators=[DataRequired()])
    booking_date = DateField("Date", validators=[DataRequired()], default=date.today)
    start_time = TimeField("Start Time", validators=[DataRequired()])
    end_time = TimeField("End Time", validators=[DataRequired()])
    participants_count = IntegerField("Number of Participants", validators=[DataRequired(), NumberRange(min=1)], default=1)
    purpose = StringField("Purpose (Optional)", validators=[Optional(), Length(max=200)])
