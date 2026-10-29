from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app.students import students_bp
from app.students.forms import StudentProfileForm, RoomSearchForm, RoomAllocationForm, TransferRequestForm, TransferReviewForm
from app.students import services
from app.models.student import StudentProfile, RoomAllocation, RoomTransferRequest
from app.models.hostel import Hostel, Room, Bed
from app.extensions import db


def require_student(f):
    """Decorator to ensure user has student role"""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.has_role("student"):
            flash("Access denied. Student role required.", "danger")
            return redirect(url_for("main.dashboard"))
        return f(*args, **kwargs)
    return decorated_function


# ============ Student Dashboard ============

@students_bp.route("/")
@require_student
def index():
    """Student dashboard"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        flash("Please complete your profile first.", "warning")
        return redirect(url_for("students.profile_create"))
    
    stats = services.get_student_dashboard_stats(profile.id)
    
    # Get current allocation
    current_allocation = RoomAllocation.query.filter_by(
        student_id=profile.id,
        status="active"
    ).first()
    
    # Get pending transfer requests
    pending_transfers = RoomTransferRequest.query.filter_by(
        student_id=profile.id,
        status="pending"
    ).all()
    
    return render_template("students/index.html",
                         profile=profile,
                         stats=stats,
                         current_allocation=current_allocation,
                         pending_transfers=pending_transfers)


# ============ Profile Management ============

@students_bp.route("/profile/create", methods=["GET", "POST"])
@require_student
def profile_create():
    """Create student profile"""
    # Check if profile already exists
    existing = StudentProfile.query.filter_by(user_id=current_user.id).first()
    if existing:
        return redirect(url_for("students.profile_edit"))
    
    form = StudentProfileForm()
    
    if form.validate_on_submit():
        try:
            services.create_student_profile(
                current_user.id,
                form.data,
                request.files
            )
            flash("Profile created successfully!", "success")
            return redirect(url_for("students.index"))
        except Exception as e:
            flash(f"Error creating profile: {str(e)}", "danger")
    
    return render_template("students/profile_form.html", form=form, action="Create")


@students_bp.route("/profile/edit", methods=["GET", "POST"])
@require_student
def profile_edit():
    """Edit student profile"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        return redirect(url_for("students.profile_create"))
    
    form = StudentProfileForm(obj=profile)
    
    if form.validate_on_submit():
        try:
            services.update_student_profile(profile, form.data, request.files)
            flash("Profile updated successfully!", "success")
            return redirect(url_for("students.index"))
        except Exception as e:
            flash(f"Error updating profile: {str(e)}", "danger")
    
    return render_template("students/profile_form.html", form=form, action="Update", profile=profile)


@students_bp.route("/profile")
@require_student
def profile_view():
    """View student profile"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        return redirect(url_for("students.profile_create"))
    
    return render_template("students/profile_view.html", profile=profile)


# ============ Room Search & Allocation ============

@students_bp.route("/rooms/search", methods=["GET", "POST"])
@require_student
def room_search():
    """Search available rooms"""
    form = RoomSearchForm()
    form.hostel_id.choices = [(0, "All Hostels")] + [(h.id, h.name) for h in Hostel.query.filter_by(is_active=True).all()]
    
    hostel_id = request.args.get("hostel_id", type=int) or None
    room_type = request.args.get("room_type") or None
    min_rent = request.args.get("min_rent", type=int)
    max_rent = request.args.get("max_rent", type=int)
    
    available_rooms = []
    if request.method == "POST" or any([hostel_id, room_type, min_rent, max_rent]):
        if request.method == "POST":
            hostel_id = form.hostel_id.data if form.hostel_id.data != 0 else None
            room_type = form.room_type.data if form.room_type.data else None
            min_rent = form.min_rent.data
            max_rent = form.max_rent.data
        
        available_rooms = services.search_available_rooms(
            hostel_id=hostel_id,
            room_type=room_type,
            min_rent=min_rent,
            max_rent=max_rent
        )
    
    return render_template("students/room_search.html",
                         form=form,
                         available_rooms=available_rooms)


@students_bp.route("/rooms/<int:room_id>")
@require_student
def room_detail(room_id):
    """View room details"""
    room = Room.query.get_or_404(room_id)
    available_beds = services.get_available_beds_for_room(room_id)
    
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    has_allocation = False
    if profile:
        has_allocation = RoomAllocation.query.filter_by(
            student_id=profile.id,
            status="active"
        ).first() is not None
    
    return render_template("students/room_detail.html",
                         room=room,
                         available_beds=available_beds,
                         has_allocation=has_allocation)


@students_bp.route("/rooms/<int:room_id>/allocate", methods=["GET", "POST"])
@require_student
def room_allocate(room_id):
    """Allocate room to student"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    if not profile:
        flash("Please complete your profile first.", "warning")
        return redirect(url_for("students.profile_create"))
    
    # Check if already has allocation
    existing = RoomAllocation.query.filter_by(student_id=profile.id, status="active").first()
    if existing:
        flash("You already have an active room allocation.", "warning")
        return redirect(url_for("students.index"))
    
    room = Room.query.get_or_404(room_id)
    form = RoomAllocationForm()
    
    # Get available beds for this room
    available_beds = services.get_available_beds_for_room(room_id)
    form.bed_id.choices = [(b.id, f"Bed {b.bed_number}") for b in available_beds]
    
    if not available_beds:
        flash("No beds available in this room.", "warning")
        return redirect(url_for("students.room_search"))
    
    if form.validate_on_submit():
        try:
            services.allocate_room(
                profile.id,
                form.bed_id.data,
                form.start_date.data,
                form.end_date.data,
                current_user.id,
                form.allocation_notes.data
            )
            flash("Room allocated successfully!", "success")
            return redirect(url_for("students.index"))
        except ValueError as e:
            flash(str(e), "danger")
        except Exception as e:
            flash(f"Error allocating room: {str(e)}", "danger")
    
    return render_template("students/room_allocate.html", form=form, room=room)


# ============ Transfer Requests ============

@students_bp.route("/transfers/create", methods=["GET", "POST"])
@require_student
def transfer_create():
    """Create transfer request"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    if not profile:
        flash("Profile not found.", "danger")
        return redirect(url_for("students.index"))
    
    # Get current allocation
    current_allocation = RoomAllocation.query.filter_by(
        student_id=profile.id,
        status="active"
    ).first()
    
    if not current_allocation:
        flash("You don't have an active room allocation.", "warning")
        return redirect(url_for("students.index"))
    
    form = TransferRequestForm()
    
    # Get all available beds except current one
    available_beds = Bed.query.filter(
        Bed.status == "available",
        Bed.is_active == True,
        Bed.id != current_allocation.bed_id
    ).all()
    
    form.requested_bed_id.choices = [
        (b.id, f"{b.room.floor.building.hostel.name} - {b.room.room_number} - Bed {b.bed_number}")
        for b in available_beds
    ]
    
    if form.validate_on_submit():
        try:
            services.create_transfer_request(
                profile.id,
                current_allocation.bed_id,
                form.requested_bed_id.data,
                form.reason.data
            )
            flash("Transfer request submitted successfully!", "success")
            return redirect(url_for("students.index"))
        except ValueError as e:
            flash(str(e), "danger")
        except Exception as e:
            flash(f"Error creating transfer request: {str(e)}", "danger")
    
    return render_template("students/transfer_create.html",
                         form=form,
                         current_allocation=current_allocation)


@students_bp.route("/transfers")
@require_student
def transfer_list():
    """List all transfer requests for student"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    if not profile:
        return redirect(url_for("students.profile_create"))
    
    transfers = RoomTransferRequest.query.filter_by(student_id=profile.id).order_by(
        RoomTransferRequest.created_at.desc()
    ).all()
    
    return render_template("students/transfer_list.html", transfers=transfers)
