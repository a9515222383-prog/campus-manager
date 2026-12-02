"""Sports routes for HostelOS."""
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from datetime import date, datetime
from app.sports import sports_bp
from app.sports.forms import SportsFacilityForm, SportsBookingForm
from app.sports.services import (
    create_facility, create_booking, cancel_booking,
    get_student_bookings, get_facility_bookings,
    get_available_facilities, get_booking_stats
)
from app.models import SportsFacility, SportsBooking
from app.auth.services import require_permission
from app.extensions import db


@sports_bp.route("/")
@login_required
def index():
    """Sports dashboard."""
    facilities = SportsFacility.query.filter_by(is_active=True).all()
    
    if hasattr(current_user, "student_profile") and current_user.student_profile:
        # Student view
        my_bookings = get_student_bookings(current_user.student_profile.id)[:5]
        upcoming = [b for b in my_bookings if b.is_upcoming]
        return render_template("sports/index.html", 
                             facilities=facilities,
                             bookings=upcoming[:3])
    else:
        # Admin/Staff view
        stats = get_booking_stats()
        return render_template("sports/index.html", 
                             facilities=facilities,
                             stats=stats)


@sports_bp.route("/facilities")
@login_required
def facility_list():
    """List all facilities."""
    facilities = SportsFacility.query.all()
    return render_template("sports/facilities.html", facilities=facilities)


@sports_bp.route("/facilities/create", methods=["GET", "POST"])
@login_required
@require_permission("sports.manage")
def facility_create():
    """Create new facility."""
    form = SportsFacilityForm()
    
    if form.validate_on_submit():
        facility = create_facility(
            name=form.name.data,
            facility_type=form.facility_type.data,
            sport_type=form.sport_type.data,
            capacity=form.capacity.data,
            description=form.description.data
        )
        
        flash("Facility created successfully!", "success")
        return redirect(url_for("sports.facility_list"))
    
    return render_template("sports/facility_form.html", form=form)


@sports_bp.route("/book", methods=["GET", "POST"])
@login_required
@require_permission("sports.book")
def book():
    """Book a facility."""
    if not hasattr(current_user, "student_profile") or not current_user.student_profile:
        flash("Student profile required to make bookings.", "warning")
        return redirect(url_for("main.index"))
    
    form = SportsBookingForm()
    
    # Populate facility choices
    facilities = SportsFacility.query.filter_by(is_active=True).all()
    form.facility_id.choices = [(f.id, f"{f.name} ({f.sport_type})") for f in facilities]
    
    if form.validate_on_submit():
        try:
            booking = create_booking(
                facility_id=form.facility_id.data,
                student_id=current_user.student_profile.id,
                booking_date=form.booking_date.data,
                start_time=form.start_time.data,
                end_time=form.end_time.data,
                participants_count=form.participants_count.data,
                purpose=form.purpose.data
            )
            
            flash(f"Booking request submitted! Reference: {booking.booking_number}. Awaiting approval from sports authority.", "success")
            return redirect(url_for("sports.my_bookings"))
        except ValueError as e:
            flash(str(e), "danger")
    
    return render_template("sports/book.html", form=form, facilities=facilities)


@sports_bp.route("/my-bookings")
@login_required
def my_bookings():
    """Student's own bookings."""
    if not hasattr(current_user, "student_profile") or not current_user.student_profile:
        flash("Student profile required to view bookings.", "warning")
        return redirect(url_for("main.index"))
    
    bookings = get_student_bookings(current_user.student_profile.id)
    
    # Calculate stats
    total = len(bookings)
    upcoming = len([b for b in bookings if b.is_upcoming])
    completed = len([b for b in bookings if b.status == "completed"])
    cancelled = len([b for b in bookings if b.status == "cancelled"])
    
    stats = {
        "total": total,
        "upcoming": upcoming,
        "completed": completed,
        "cancelled": cancelled
    }
    
    return render_template("sports/my_bookings.html", bookings=bookings, stats=stats)


@sports_bp.route("/bookings/<int:id>")
@login_required
def booking_detail(id):
    """View booking details."""
    booking = SportsBooking.query.get_or_404(id)
    
    # Check permission
    if current_user.has_permission("sports.manage"):
        pass  # Admin can view all
    elif hasattr(current_user, "student_profile") and current_user.student_profile.id == booking.student_id:
        pass  # Student can view own
    else:
        abort(403)
    
    return render_template("sports/booking_detail.html", booking=booking)


@sports_bp.route("/bookings/<int:id>/cancel", methods=["POST"])
@login_required
def cancel_booking_route(id):
    """Cancel a booking."""
    booking = SportsBooking.query.get_or_404(id)
    
    # Check permission
    if not hasattr(current_user, "student_profile") or current_user.student_profile.id != booking.student_id:
        if not current_user.has_permission("sports.manage"):
            abort(403)
    
    try:
        cancel_booking(id, request.form.get("reason"))
        flash("Booking cancelled successfully!", "success")
    except ValueError as e:
        flash(str(e), "danger")
    
    return redirect(url_for("sports.my_bookings"))


@sports_bp.route("/manage")
@login_required
@require_permission("sports.manage")
def manage():
    """Manage all bookings."""
    today = date.today()
    bookings = SportsBooking.query.filter(
        SportsBooking.booking_date >= today,
        SportsBooking.status.in_(["approved", "pending"])
    ).order_by(SportsBooking.booking_date, SportsBooking.start_time).all()
    
    stats = get_booking_stats()
    
    return render_template("sports/manage.html", bookings=bookings, stats=stats)


@sports_bp.route("/authority-dashboard")
@login_required
@require_permission("sports.manage")
def authority_dashboard():
    """Sports authority dashboard for approving bookings."""
    # Get pending bookings
    pending_bookings = SportsBooking.query.filter_by(status="pending").order_by(
        SportsBooking.created_at.desc()
    ).all()
    
    # Get today's approved bookings
    today = date.today()
    todays_bookings = SportsBooking.query.filter(
        SportsBooking.booking_date == today,
        SportsBooking.status == "approved"
    ).order_by(SportsBooking.start_time).all()
    
    # Statistics
    total_pending = len(pending_bookings)
    total_approved_today = len(todays_bookings)
    total_bookings = SportsBooking.query.count()
    
    stats = {
        "pending": total_pending,
        "approved_today": total_approved_today,
        "total": total_bookings
    }
    
    return render_template("sports/authority_dashboard.html",
                          pending_bookings=pending_bookings,
                          todays_bookings=todays_bookings,
                          stats=stats)


@sports_bp.route("/bookings/<int:id>/approve", methods=["POST"])
@login_required
@require_permission("sports.manage")
def approve_booking(id):
    """Approve a booking."""
    booking = SportsBooking.query.get_or_404(id)
    
    if booking.status != "pending":
        flash("Booking is not pending approval.", "warning")
        return redirect(url_for("sports.authority_dashboard"))
    
    booking.status = "approved"
    booking.approved_by = current_user.id
    booking.approved_at = datetime.now()
    db.session.commit()
    
    flash(f"Booking {booking.booking_number} approved successfully!", "success")
    return redirect(url_for("sports.authority_dashboard"))


@sports_bp.route("/bookings/<int:id>/reject", methods=["POST"])
@login_required
@require_permission("sports.manage")
def reject_booking(id):
    """Reject a booking."""
    booking = SportsBooking.query.get_or_404(id)
    reason = request.form.get("reason", "")
    
    if booking.status != "pending":
        flash("Booking is not pending approval.", "warning")
        return redirect(url_for("sports.authority_dashboard"))
    
    booking.status = "rejected"
    booking.rejection_reason = reason
    booking.approved_by = current_user.id
    booking.approved_at = datetime.now()
    db.session.commit()
    
    flash(f"Booking {booking.booking_number} rejected.", "info")
    return redirect(url_for("sports.authority_dashboard"))
