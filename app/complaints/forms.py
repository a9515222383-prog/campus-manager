"""Complaints forms for HostelOS."""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, HiddenField
from wtforms.validators import DataRequired, Length, Optional


class ComplaintForm(FlaskForm):
    """Form for submitting complaints."""
    category = SelectField("Category", choices=[
        ("electrical", "Electrical"),
        ("plumbing", "Plumbing"),
        ("furniture", "Furniture"),
        ("cleaning", "Cleaning"),
        ("food", "Food/Mess"),
        ("other", "Other")
    ], validators=[DataRequired()])
    
    priority = SelectField("Priority", choices=[
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("urgent", "Urgent")
    ], validators=[DataRequired()], default="medium")
    
    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    description = TextAreaField("Description", validators=[DataRequired(), Length(min=20, max=2000)])
    room_id = SelectField("Room (Optional)", coerce=int, validators=[Optional()])


class ComplaintAssignForm(FlaskForm):
    """Form for assigning complaints."""
    assigned_to = SelectField("Assign To", coerce=int, validators=[DataRequired()])


class ComplaintResolveForm(FlaskForm):
    """Form for resolving complaints."""
    resolution_notes = TextAreaField("Resolution Notes", validators=[DataRequired(), Length(max=1000)])


class ComplaintCommentForm(FlaskForm):
    """Form for adding comments to complaints."""
    comment = TextAreaField("Comment", validators=[DataRequired(), Length(max=1000)])
    is_internal = SelectField("Visibility", choices=[
        ("0", "Visible to Student"),
        ("1", "Internal Note")
    ], coerce=int, default="0")
