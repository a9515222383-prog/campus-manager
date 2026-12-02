"""Mess forms for HostelOS."""
from flask_wtf import FlaskForm
from wtforms import SelectField, DateField, TextAreaField, StringField, FloatField, IntegerField
from wtforms.validators import DataRequired, Length, Optional, NumberRange


class MessMenuForm(FlaskForm):
    """Form for creating/editing mess menu."""
    hostel_id = SelectField("Hostel", coerce=int, validators=[DataRequired()])
    menu_date = DateField("Date", validators=[DataRequired()])
    meal_type = SelectField("Meal Type", choices=[
        ("breakfast", "Breakfast"),
        ("lunch", "Lunch"),
        ("dinner", "Dinner"),
        ("snacks", "Snacks")
    ], validators=[DataRequired()])
    items = TextAreaField("Menu Items (comma-separated)", validators=[DataRequired(), Length(max=1000)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=500)])


class MessAttendanceForm(FlaskForm):
    """Form for marking mess attendance."""
    attendance_date = DateField("Date", validators=[DataRequired()])
    meal_type = SelectField("Meal Type", choices=[
        ("breakfast", "Breakfast"),
        ("lunch", "Lunch"),
        ("dinner", "Dinner"),
        ("snacks", "Snacks")
    ], validators=[DataRequired()])


class MessBillForm(FlaskForm):
    """Form for generating mess bills."""
    billing_month = DateField("Billing Month", validators=[DataRequired()])
    breakfast_rate = IntegerField("Breakfast Rate (₹)", validators=[DataRequired(), NumberRange(min=0)])
    lunch_rate = IntegerField("Lunch Rate (₹)", validators=[DataRequired(), NumberRange(min=0)])
    dinner_rate = IntegerField("Dinner Rate (₹)", validators=[DataRequired(), NumberRange(min=0)])
    snacks_rate = IntegerField("Snacks Rate (₹)", validators=[DataRequired(), NumberRange(min=0)])


class MessInventoryForm(FlaskForm):
    """Form for managing mess inventory."""
    hostel_id = SelectField("Hostel", coerce=int, validators=[DataRequired()])
    item_name = StringField("Item Name", validators=[DataRequired(), Length(max=100)])
    category = SelectField("Category", choices=[
        ("grains", "Grains"),
        ("vegetables", "Vegetables"),
        ("dairy", "Dairy"),
        ("spices", "Spices"),
        ("beverages", "Beverages"),
        ("other", "Other")
    ], validators=[DataRequired()])
    quantity = FloatField("Quantity", validators=[DataRequired(), NumberRange(min=0)])
    unit = StringField("Unit (kg/liters/pieces)", validators=[DataRequired(), Length(max=20)])
    reorder_level = FloatField("Reorder Level", validators=[DataRequired(), NumberRange(min=0)])


class MessDailyUsageForm(FlaskForm):
    """Form for recording daily usage of inventory items."""
    hostel_id = SelectField("Hostel", coerce=int, validators=[Optional()])
    inventory_id = IntegerField("Item", validators=[DataRequired()])
    usage_date = DateField("Usage Date", validators=[DataRequired()])
    meal_type = SelectField("Meal Type", choices=[
        ("", "-- Select if applicable --"),
        ("breakfast", "Breakfast"),
        ("lunch", "Lunch"),
        ("dinner", "Dinner"),
        ("snacks", "Snacks")
    ], validators=[Optional()])
    quantity_used = FloatField("Quantity Used", validators=[DataRequired(), NumberRange(min=0)])
    purpose = StringField("Purpose", validators=[Optional(), Length(max=100)])
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=500)])
