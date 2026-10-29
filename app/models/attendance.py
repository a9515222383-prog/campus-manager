"""Attendance tracking models for HostelOS."""
from datetime import datetime, date
from app.extensions import db


class Attendance(db.Model):
    """Daily attendance records for students."""
    __tablename__ = "attendance"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)
    
    attendance_date = db.Column(db.Date, nullable=False)
    is_present = db.Column(db.Boolean, default=False, nullable=False)
    
    check_in_time = db.Column(db.Time, nullable=True)
    check_out_time = db.Column(db.Time, nullable=True)
    
    marked_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    marked_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    notes = db.Column(db.String(500), nullable=True)
    
    # Relationships
    student = db.relationship("StudentProfile", backref="attendance_records")
    marker = db.relationship("User", backref="marked_attendance")
    
    # Unique constraint
    __table_args__ = (
        db.UniqueConstraint("student_id", "attendance_date", name="uix_student_date_attendance"),
    )
    
    def __repr__(self):
        return f"<Attendance {self.student.user.full_name} - {self.attendance_date}>"


class Announcement(db.Model):
    """Hostel announcements and notices."""
    __tablename__ = "announcements"

    id = db.Column(db.Integer, primary_key=True)
    hostel_id = db.Column(db.Integer, db.ForeignKey("hostels.id"), nullable=True)  # Null for all hostels
    
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    
    priority = db.Column(db.String(20), nullable=False, default="normal")  # low, normal, high, urgent
    category = db.Column(db.String(50), nullable=False, default="general")  # general, maintenance, event, emergency
    
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    published_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=True)
    
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    hostel = db.relationship("Hostel", backref="announcements")
    creator = db.relationship("User", backref="created_announcements")
    
    def __repr__(self):
        return f"<Announcement {self.title}>"
    
    @property
    def is_expired(self):
        """Check if announcement has expired."""
        if self.expires_at:
            return datetime.utcnow() > self.expires_at
        return False
    
    @property
    def is_visible(self):
        """Check if announcement should be visible."""
        return self.is_active and not self.is_expired
