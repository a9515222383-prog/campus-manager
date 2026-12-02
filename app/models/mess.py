"""Mess and food management models for HostelOS."""
from datetime import datetime, date
from app.extensions import db


class MessMenu(db.Model):
    """Daily mess menu for meals."""
    __tablename__ = "mess_menus"

    id = db.Column(db.Integer, primary_key=True)
    hostel_id = db.Column(db.Integer, db.ForeignKey("hostels.id"), nullable=False)
    
    menu_date = db.Column(db.Date, nullable=False)
    meal_type = db.Column(db.String(20), nullable=False)  # breakfast, lunch, dinner, snacks
    
    items = db.Column(db.Text, nullable=False)  # Comma-separated menu items
    description = db.Column(db.Text, nullable=True)
    
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    hostel = db.relationship("Hostel", backref="mess_menus")
    creator = db.relationship("User", backref="created_menus")
    
    # Unique constraint
    __table_args__ = (
        db.UniqueConstraint("hostel_id", "menu_date", "meal_type", name="uix_hostel_date_meal"),
    )
    
    def __repr__(self):
        return f"<MessMenu {self.menu_date} - {self.meal_type}>"
    
    @property
    def items_list(self):
        """Return menu items as a list."""
        return [item.strip() for item in self.items.split(",") if item.strip()]


class MessAttendance(db.Model):
    """Mess attendance tracking for meals."""
    __tablename__ = "mess_attendance"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)
    
    attendance_date = db.Column(db.Date, nullable=False)
    meal_type = db.Column(db.String(20), nullable=False)  # breakfast, lunch, dinner, snacks
    
    is_present = db.Column(db.Boolean, default=False, nullable=False)
    marked_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    marked_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    
    # Relationships
    student = db.relationship("StudentProfile", backref="mess_attendance")
    marker = db.relationship("User", backref="marked_mess_attendance")
    
    # Unique constraint
    __table_args__ = (
        db.UniqueConstraint("student_id", "attendance_date", "meal_type", name="uix_student_date_meal"),
    )
    
    def __repr__(self):
        return f"<MessAttendance {self.student.user.full_name} - {self.attendance_date} {self.meal_type}>"


class MessBill(db.Model):
    """Monthly mess bills for students."""
    __tablename__ = "mess_bills"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)
    
    billing_month = db.Column(db.Date, nullable=False)  # First day of the month
    
    # Meal counts
    breakfast_count = db.Column(db.Integer, nullable=False, default=0)
    lunch_count = db.Column(db.Integer, nullable=False, default=0)
    dinner_count = db.Column(db.Integer, nullable=False, default=0)
    snacks_count = db.Column(db.Integer, nullable=False, default=0)
    
    # Amounts in paise
    breakfast_rate = db.Column(db.Integer, nullable=False, default=0)
    lunch_rate = db.Column(db.Integer, nullable=False, default=0)
    dinner_rate = db.Column(db.Integer, nullable=False, default=0)
    snacks_rate = db.Column(db.Integer, nullable=False, default=0)
    
    subtotal = db.Column(db.Integer, nullable=False, default=0)
    total_amount = db.Column(db.Integer, nullable=False, default=0)
    
    status = db.Column(db.String(20), nullable=False, default="draft")  # draft, finalized, invoiced
    
    generated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    finalized_at = db.Column(db.DateTime, nullable=True)
    finalized_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    
    notes = db.Column(db.Text, nullable=True)
    
    # Relationships
    student = db.relationship("StudentProfile", backref="mess_bills")
    finalizer = db.relationship("User", backref="finalized_mess_bills")
    
    # Unique constraint
    __table_args__ = (
        db.UniqueConstraint("student_id", "billing_month", name="uix_student_month"),
    )
    
    def __repr__(self):
        return f"<MessBill {self.student.user.full_name} - {self.billing_month.strftime('%B %Y')}>"
    
    @property
    def total_meals(self):
        """Total number of meals consumed."""
        return self.breakfast_count + self.lunch_count + self.dinner_count + self.snacks_count
    
    def calculate_amount(self):
        """Calculate total amount based on rates and counts."""
        self.subtotal = (
            (self.breakfast_count * self.breakfast_rate) +
            (self.lunch_count * self.lunch_rate) +
            (self.dinner_count * self.dinner_rate) +
            (self.snacks_count * self.snacks_rate)
        )
        self.total_amount = self.subtotal


class MessInventory(db.Model):
    """Mess inventory tracking."""
    __tablename__ = "mess_inventory"

    id = db.Column(db.Integer, primary_key=True)
    hostel_id = db.Column(db.Integer, db.ForeignKey("hostels.id"), nullable=False)
    
    item_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # grains, vegetables, dairy, spices, beverages, other
    
    quantity = db.Column(db.Float, nullable=False, default=0)
    unit = db.Column(db.String(20), nullable=False)  # kg, liters, pieces, etc.
    
    reorder_level = db.Column(db.Float, nullable=False, default=0)
    
    last_updated = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    
    # Relationships
    hostel = db.relationship("Hostel", backref="mess_inventory")
    updater = db.relationship("User", backref="updated_inventory")
    
    def __repr__(self):
        return f"<MessInventory {self.item_name}>"
    
    @property
    def needs_reorder(self):
        """Check if item is below reorder level."""
        return self.quantity <= self.reorder_level


class MessDailyUsage(db.Model):
    """Daily usage tracking for mess inventory items."""
    __tablename__ = "mess_daily_usage"

    id = db.Column(db.Integer, primary_key=True)
    inventory_id = db.Column(db.Integer, db.ForeignKey("mess_inventory.id"), nullable=False)
    hostel_id = db.Column(db.Integer, db.ForeignKey("hostels.id"), nullable=False)
    
    usage_date = db.Column(db.Date, nullable=False, default=date.today)
    meal_type = db.Column(db.String(20), nullable=True)  # breakfast, lunch, dinner, snacks (optional)
    
    quantity_used = db.Column(db.Float, nullable=False, default=0)
    unit = db.Column(db.String(20), nullable=False)
    
    purpose = db.Column(db.String(100), nullable=True)  # cooking, serving, wastage, etc.
    notes = db.Column(db.Text, nullable=True)
    
    recorded_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recorded_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    
    # Relationships
    inventory_item = db.relationship("MessInventory", backref="daily_usage")
    hostel = db.relationship("Hostel", backref="mess_daily_usage")
    recorder = db.relationship("User", backref="recorded_usage")
    
    def __repr__(self):
        return f"<MessDailyUsage {self.inventory_item.item_name} - {self.usage_date}>"
    
    @property
    def recorded_time_display(self):
        """Return formatted local time for display."""
        return self.recorded_at.strftime('%I:%M %p')
