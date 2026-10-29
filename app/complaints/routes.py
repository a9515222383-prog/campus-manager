"""Complaints routes for HostelOS."""
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.complaints import complaints_bp
from app.complaints.forms import ComplaintForm, ComplaintAssignForm, ComplaintResolveForm, ComplaintCommentForm
from app.complaints.services import (
    create_complaint, assign_complaint, update_complaint_status,
    resolve_complaint, add_comment, get_student_complaints,
    get_complaints_by_status, get_complaint_stats
)
from app.models import Complaint, Room, User
from app.auth.services import require_permission


@complaints_bp.route("/")
@login_required
def index():
    """Complaints dashboard."""
    if current_user.has_permission("complaints.manage"):
        # Admin/staff view
        stats = get_complaint_stats()
        pending = get_complaints_by_status("pending")[:10]
        return render_template("complaints/index.html", stats=stats, pending=pending)
    elif hasattr(current_user, "student_profile"):
        # Student view
        return redirect(url_for("complaints.my_complaints"))
    else:
        abort(403)


@complaints_bp.route("/submit", methods=["GET", "POST"])
@login_required
@require_permission("complaints.submit")
def submit():
    """Submit a new complaint."""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.index"))
    
    form = ComplaintForm()
    
    # Populate room choices (student's current room or all rooms)
    if current_user.student_profile.current_allocation:
        rooms = [current_user.student_profile.current_allocation.room]
    else:
        rooms = Room.query.all()
    
    form.room_id.choices = [(0, "Not specific to a room")] + [(r.id, f"{r.room_number} - {r.floor.building.name}") for r in rooms]
    
    if form.validate_on_submit():
        room_id = form.room_id.data if form.room_id.data != 0 else None
        
        complaint = create_complaint(
            student_id=current_user.student_profile.id,
            hostel_id=current_user.student_profile.current_allocation.room.floor.building.hostel_id if current_user.student_profile.current_allocation else 1,
            category=form.category.data,
            priority=form.priority.data,
            title=form.title.data,
            description=form.description.data,
            room_id=room_id
        )
        
        flash(f"Complaint submitted successfully! Reference: {complaint.complaint_number}", "success")
        return redirect(url_for("complaints.view", id=complaint.id))
    
    return render_template("complaints/submit.html", form=form)


@complaints_bp.route("/<int:id>")
@login_required
def view(id):
    """View complaint details."""
    complaint = Complaint.query.get_or_404(id)
    
    # Check permission
    if current_user.has_permission("complaints.manage"):
        pass  # Admin can view all
    elif hasattr(current_user, "student_profile") and current_user.student_profile.id == complaint.student_id:
        pass  # Student can view own
    else:
        abort(403)
    
    # Filter comments for students (hide internal notes)
    if not current_user.has_permission("complaints.manage"):
        comments = [c for c in complaint.comments if not c.is_internal]
    else:
        comments = complaint.comments
    
    return render_template("complaints/view.html", complaint=complaint, comments=comments)


@complaints_bp.route("/<int:id>/assign", methods=["GET", "POST"])
@login_required
@require_permission("complaints.manage")
def assign(id):
    """Assign complaint to staff."""
    complaint = Complaint.query.get_or_404(id)
    form = ComplaintAssignForm()
    
    # Get maintenance staff
    staff = User.query.filter(User.roles.any(name="maintenance_staff")).all()
    form.assigned_to.choices = [(s.id, s.full_name) for s in staff]
    
    if form.validate_on_submit():
        assign_complaint(id, form.assigned_to.data)
        flash("Complaint assigned successfully!", "success")
        return redirect(url_for("complaints.view", id=id))
    
    return render_template("complaints/assign.html", form=form, complaint=complaint)


@complaints_bp.route("/<int:id>/resolve", methods=["GET", "POST"])
@login_required
@require_permission("complaints.manage")
def resolve(id):
    """Resolve a complaint."""
    complaint = Complaint.query.get_or_404(id)
    form = ComplaintResolveForm()
    
    if form.validate_on_submit():
        resolve_complaint(id, form.resolution_notes.data)
        flash("Complaint resolved successfully!", "success")
        return redirect(url_for("complaints.view", id=id))
    
    return render_template("complaints/resolve.html", form=form, complaint=complaint)


@complaints_bp.route("/<int:id>/comment", methods=["POST"])
@login_required
def add_comment_route(id):
    """Add comment to complaint."""
    complaint = Complaint.query.get_or_404(id)
    
    # Check permission
    if not current_user.has_permission("complaints.manage"):
        if not hasattr(current_user, "student_profile") or current_user.student_profile.id != complaint.student_id:
            abort(403)
    
    form = ComplaintCommentForm()
    
    if form.validate_on_submit():
        is_internal = bool(form.is_internal.data) if current_user.has_permission("complaints.manage") else False
        add_comment(id, form.comment.data, is_internal)
        flash("Comment added!", "success")
    
    return redirect(url_for("complaints.view", id=id))


@complaints_bp.route("/<int:id>/status/<status>", methods=["POST"])
@login_required
@require_permission("complaints.manage")
def update_status(id, status):
    """Update complaint status."""
    valid_statuses = ["pending", "assigned", "in_progress", "resolved", "closed", "rejected"]
    
    if status not in valid_statuses:
        abort(400)
    
    update_complaint_status(id, status)
    flash(f"Complaint status updated to {status}!", "success")
    
    return redirect(url_for("complaints.view", id=id))


@complaints_bp.route("/my-complaints")
@login_required
def my_complaints():
    """Student's own complaints."""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.index"))
    
    complaints = get_student_complaints(current_user.student_profile.id)
    
    # Calculate stats
    total = len(complaints)
    open_count = len([c for c in complaints if c.status not in ["resolved", "closed", "rejected"]])
    resolved = len([c for c in complaints if c.status in ["resolved", "closed"]])
    
    stats = {
        "total": total,
        "open": open_count,
        "resolved": resolved
    }
    
    return render_template("complaints/my_complaints.html", complaints=complaints, stats=stats)


@complaints_bp.route("/manage")
@login_required
@require_permission("complaints.manage")
def manage():
    """Manage all complaints."""
    status = request.args.get("status", "pending")
    
    if status == "all":
        complaints = Complaint.query.order_by(Complaint.created_at.desc()).all()
    else:
        complaints = get_complaints_by_status(status)
    
    stats = get_complaint_stats()
    
    return render_template("complaints/manage.html", complaints=complaints, stats=stats, current_status=status)
