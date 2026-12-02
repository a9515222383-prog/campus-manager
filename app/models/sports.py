"""Sports facility management models for HostelOS."""
from datetime import datetime, date, time
from app.extensions import db


class SportsFacility(db.Model):
    """Sports facilities available for booking."""
    __tablename__ = "sports_facilities"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    facility_type = db.Column(db.String(50), nullable=False)  # indoor, outdoor
    sport_type = db.Column(db.String(50), nullable=False)  # cricket, football, badminton, tennis, gym, etc.
    
    capacity = db.Column(db.Integer, nullable=False, default=1)
    description = db.Column(db.Text, nullable=True)
    
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Operating hours
    opens_at = db.Column(db.Time, nullable=False, default=time(6, 0))
    closes_at = db.Column(db.Time, nullable=False, default=time(22, 0))
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<SportsFacility {self.name}>"
    
    @property
    def is_open_now(self):
        """Check if facility is currently open."""
        now = datetime.utcnow().time()
        return self.opens_at <= now <= self.closes_at


class SportsBooking(db.Model):
    """Sports facility bookings by students."""
    __tablename__ = "sports_bookings"

    id = db.Column(db.Integer, primary_key=True)
    booking_number = db.Column(db.String(50), unique=True, nullable=False)
    
    facility_id = db.Column(db.Integer, db.ForeignKey("sports_facilities.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)
    
    booking_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    
    participants_count = db.Column(db.Integer, nullable=False, default=1)
    purpose = db.Column(db.String(200), nullable=True)
    
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending, approved, rejected, cancelled, completed
    
    approved_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    rejection_reason = db.Column(db.Text, nullable=True)
    
    cancelled_at = db.Column(db.DateTime, nullable=True)
    cancellation_reason = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    facility = db.relationship("SportsFacility", backref="bookings")
    student = db.relationship("StudentProfile", backref="sports_bookings")
    approver = db.relationship("User", backref="approved_bookings", foreign_keys=[approved_by])
    
    # Unique constraint
    __table_args__ = (
        db.Index("idx_booking_time", "facility_id", "booking_date", "start_time", "end_time"),
    )
    
    def __repr__(self):
        return f"<SportsBooking {self.booking_number}>"
    
    @property
    def is_upcoming(self):
        """Check if booking is in the future."""
        now = datetime.utcnow()
        booking_datetime = datetime.combine(self.booking_date, self.start_time)
        return booking_datetime > now and self.status in ["approved", "pending"]
    
    @property
    def duration_hours(self):
        """Calculate duration in hours."""
        start = datetime.combine(date.today(), self.start_time)
        end = datetime.combine(date.today(), self.end_time)
        return (end - start).seconds / 3600
