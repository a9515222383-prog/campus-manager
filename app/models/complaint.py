"""Complaint management models for HostelOS."""
from datetime import datetime
from app.extensions import db


class Complaint(db.Model):
    """Student complaints and maintenance requests."""
    __tablename__ = "complaints"

    id = db.Column(db.Integer, primary_key=True)
    complaint_number = db.Column(db.String(50), unique=True, nullable=False)
    
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)
    hostel_id = db.Column(db.Integer, db.ForeignKey("hostels.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=True)
    
    category = db.Column(db.String(50), nullable=False)  # electrical, plumbing, furniture, cleaning, food, other
    priority = db.Column(db.String(20), nullable=False, default="medium")  # low, medium, high, urgent
    
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending, assigned, in_progress, resolved, closed, rejected
    
    assigned_to = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    assigned_at = db.Column(db.DateTime, nullable=True)
    
    resolved_at = db.Column(db.DateTime, nullable=True)
    resolution_notes = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student = db.relationship("StudentProfile", backref="complaints")
    hostel = db.relationship("Hostel", backref="complaints")
    room = db.relationship("Room", backref="complaints")
    assignee = db.relationship("User", backref="assigned_complaints", foreign_keys=[assigned_to])
    
    def __repr__(self):
        return f"<Complaint {self.complaint_number}>"
    
    @property
    def is_resolved(self):
        """Check if complaint is resolved."""
        return self.status in ["resolved", "closed"]
    
    @property
    def days_open(self):
        """Calculate days since complaint was created."""
        if self.resolved_at:
            delta = self.resolved_at - self.created_at
        else:
            delta = datetime.utcnow() - self.created_at
        return delta.days


class ComplaintComment(db.Model):
    """Comments on complaints for tracking progress."""
    __tablename__ = "complaint_comments"

    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey("complaints.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    
    comment = db.Column(db.Text, nullable=False)
    is_internal = db.Column(db.Boolean, default=False, nullable=False)  # Internal notes not visible to student
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    complaint = db.relationship("Complaint", backref="comments")
    user = db.relationship("User", backref="complaint_comments")
    
    def __repr__(self):
        return f"<ComplaintComment {self.id}>"
