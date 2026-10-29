"""Complaints service layer for HostelOS."""
from datetime import datetime
from flask_login import current_user
from app.extensions import db
from app.models import Complaint, ComplaintComment


def generate_complaint_number():
    """Generate unique complaint number."""
    last_complaint = Complaint.query.order_by(Complaint.id.desc()).first()
    if last_complaint:
        last_num = int(last_complaint.complaint_number.split("-")[1])
        new_num = last_num + 1
    else:
        new_num = 1
    return f"CMP-{new_num:06d}"


def create_complaint(student_id, hostel_id, category, priority, title, description, room_id=None):
    """Create a new complaint."""
    complaint = Complaint(
        complaint_number=generate_complaint_number(),
        student_id=student_id,
        hostel_id=hostel_id,
        room_id=room_id,
        category=category,
        priority=priority,
        title=title,
        description=description
    )
    
    db.session.add(complaint)
    db.session.commit()
    
    return complaint


def assign_complaint(complaint_id, assigned_to):
    """Assign complaint to a staff member."""
    complaint = Complaint.query.get_or_404(complaint_id)
    
    complaint.assigned_to = assigned_to
    complaint.assigned_at = datetime.utcnow()
    complaint.status = "assigned"
    
    db.session.commit()
    
    return complaint


def update_complaint_status(complaint_id, status):
    """Update complaint status."""
    complaint = Complaint.query.get_or_404(complaint_id)
    
    complaint.status = status
    
    if status in ["resolved", "closed"]:
        complaint.resolved_at = datetime.utcnow()
    
    db.session.commit()
    
    return complaint


def resolve_complaint(complaint_id, resolution_notes):
    """Resolve a complaint."""
    complaint = Complaint.query.get_or_404(complaint_id)
    
    complaint.status = "resolved"
    complaint.resolution_notes = resolution_notes
    complaint.resolved_at = datetime.utcnow()
    
    db.session.commit()
    
    return complaint


def add_comment(complaint_id, comment, is_internal=False):
    """Add a comment to complaint."""
    complaint_comment = ComplaintComment(
        complaint_id=complaint_id,
        user_id=current_user.id,
        comment=comment,
        is_internal=is_internal
    )
    
    db.session.add(complaint_comment)
    db.session.commit()
    
    return complaint_comment


def get_student_complaints(student_id, status=None):
    """Get complaints for a student."""
    query = Complaint.query.filter_by(student_id=student_id)
    
    if status:
        query = query.filter_by(status=status)
    
    return query.order_by(Complaint.created_at.desc()).all()


def get_complaints_by_status(status):
    """Get complaints by status."""
    return Complaint.query.filter_by(status=status).order_by(
        Complaint.priority.desc(),
        Complaint.created_at.asc()
    ).all()


def get_complaint_stats():
    """Get complaint statistics."""
    total = Complaint.query.count()
    pending = Complaint.query.filter_by(status="pending").count()
    assigned = Complaint.query.filter_by(status="assigned").count()
    in_progress = Complaint.query.filter_by(status="in_progress").count()
    resolved = Complaint.query.filter_by(status="resolved").count()
    
    return {
        "total": total,
        "pending": pending,
        "assigned": assigned,
        "in_progress": in_progress,
        "resolved": resolved,
        "open": pending + assigned + in_progress
    }
