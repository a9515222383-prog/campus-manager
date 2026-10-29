from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField, TextAreaField, IntegerField, SelectMultipleField
from wtforms.validators import DataRequired, Email, Length, Optional, ValidationError, NumberRange
from wtforms.widgets import CheckboxInput, ListWidget
from app.models.user import User, Role
from app.models.hostel import Hostel, Building, Floor
import re


class MultiCheckboxField(SelectMultipleField):
    widget = ListWidget(prefix_label=False)
    option_widget = CheckboxInput()


class UserCreateForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email(check_deliverability=False), Length(max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    first_name = StringField("First Name", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(max=80)])
    phone = StringField("Phone", validators=[Optional(), Length(max=20)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=128)])
    is_active = BooleanField("Active", default=True)
    roles = MultiCheckboxField("Roles", coerce=int)

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower().strip()).first():
            raise ValidationError("Email already registered.")

    def validate_username(self, field):
        if User.query.filter_by(username=field.data.lower().strip()).first():
            raise ValidationError("Username already taken.")

    def validate_password(self, field):
        pw = field.data
        if not re.search(r"[A-Z]", pw):
            raise ValidationError("Password must contain at least one uppercase letter.")
        if not re.search(r"[a-z]", pw):
            raise ValidationError("Password must contain at least one lowercase letter.")
        if not re.search(r"\d", pw):
            raise ValidationError("Password must contain at least one digit.")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", pw):
            raise ValidationError("Password must contain at least one special character.")


class UserEditForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email(check_deliverability=False), Length(max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    first_name = StringField("First Name", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(max=80)])
    phone = StringField("Phone", validators=[Optional(), Length(max=20)])
    is_active = BooleanField("Active")
    is_verified = BooleanField("Verified")
    roles = MultiCheckboxField("Roles", coerce=int)

    def __init__(self, original_user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_user = original_user

    def validate_email(self, field):
        if field.data.lower() != self.original_user.email.lower():
            if User.query.filter_by(email=field.data.lower().strip()).first():
                raise ValidationError("Email already registered.")

    def validate_username(self, field):
        if field.data.lower() != self.original_user.username.lower():
            if User.query.filter_by(username=field.data.lower().strip()).first():
                raise ValidationError("Username already taken.")


class HostelForm(FlaskForm):
    name = StringField("Hostel Name", validators=[DataRequired(), Length(max=100)])
    code = StringField("Hostel Code", validators=[DataRequired(), Length(max=20)])
    gender = SelectField("Gender", choices=[("male", "Male"), ("female", "Female"), ("mixed", "Mixed")], validators=[DataRequired()])
    address = TextAreaField("Address", validators=[Optional()])
    phone = StringField("Phone", validators=[Optional(), Length(max=20)])
    total_capacity = IntegerField("Total Capacity", validators=[DataRequired(), NumberRange(min=1)])
    is_active = BooleanField("Active", default=True)


class BuildingForm(FlaskForm):
    name = StringField("Building Name", validators=[DataRequired(), Length(max=100)])
    code = StringField("Building Code", validators=[DataRequired(), Length(max=20)])
    total_floors = IntegerField("Total Floors", validators=[DataRequired(), NumberRange(min=1, max=50)])
    is_active = BooleanField("Active", default=True)


class RoomForm(FlaskForm):
    room_number = StringField("Room Number", validators=[DataRequired(), Length(max=20)])
    room_type = SelectField("Room Type", choices=[
        ("standard", "Standard"),
        ("deluxe", "Deluxe"),
        ("suite", "Suite"),
        ("shared", "Shared"),
    ], validators=[DataRequired()])
    capacity = IntegerField("Capacity (Beds)", validators=[DataRequired(), NumberRange(min=1, max=10)])
    monthly_rent = IntegerField("Monthly Rent (₹)", validators=[DataRequired(), NumberRange(min=0)])
    amenities = TextAreaField("Amenities (comma-separated)", validators=[Optional()])
    is_active = BooleanField("Active", default=True)
