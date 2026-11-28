from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app.gate_pass import gate_pass_bp
from app.gate_pass.forms import GatePassRequestForm, GatePassReviewForm, QRScanForm
from app.gate_pass import services
from app.models.gate_pass import GatePass
from app.models.student import StudentProfile
from datetime import datetime, timezone


def require_permission(perm: str):
    """Decorator to enforce permission"""
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            if not current_user.has_permission(perm):
                flash("You do not have permission to access this page.", "danger")
                return redirect(url_for("main.dashboard"))
            return f(*args, **kwargs)
        return decorated_function
    return decorator


# ============ Student Routes ============

@gate_pass_bp.route("/")
@require_permission("gate_pass.apply")
def index():
    """Student gate pass dashboard"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        flash("Please complete your profile first.", "warning")
        return redirect(url_for("students.profile_create"))
    
    stats = services.get_student_gate_pass_stats(profile.id)
    
    # Get recent gate passes
    gate_passes = GatePass.query.filter_by(student_id=profile.id).order_by(
        GatePass.created_at.desc()
    ).limit(10).all()
    
    return render_template("gate_pass/student/index.html",
                         stats=stats,
                         gate_passes=gate_passes,
                         profile=profile)


@gate_pass_bp.route("/request", methods=["GET", "POST"])
@require_permission("gate_pass.apply")
def create_request():
    """Create new gate pass request"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        flash("Please complete your profile first.", "warning")
        return redirect(url_for("students.profile_create"))
    
    form = GatePassRequestForm()
    
    if form.validate_on_submit():
        try:
            # Validate dates
            if form.departure_date.data >= form.expected_return_date.data:
                flash("Expected return date must be after departure date.", "danger")
            else:
                gate_pass = services.create_gate_pass(
                    profile.id,
                    form.data,
                    current_user.id
                )
                flash("Gate pass request submitted successfully!", "success")
                return redirect(url_for("gate_pass.view", pass_id=gate_pass.id))
        except Exception as e:
            flash(f"Error creating gate pass: {str(e)}", "danger")
    
    return render_template("gate_pass/student/create.html", form=form)


@gate_pass_bp.route("/<int:pass_id>")
@login_required
def view(pass_id):
    """View gate pass details"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    # Check permissions
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    can_view = (
        (profile and gate_pass.student_id == profile.id) or
        current_user.has_permission("gate_pass.view_all") or
        current_user.has_permission("gate_pass.approve")
    )
    
    if not can_view:
        flash("Access denied.", "danger")
        return redirect(url_for("main.dashboard"))
    
    return render_template("gate_pass/view.html", gate_pass=gate_pass)


@gate_pass_bp.route("/<int:pass_id>/cancel", methods=["POST"])
@require_permission("gate_pass.apply")
def cancel(pass_id):
    """Cancel gate pass"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    # Check ownership
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    if not profile or gate_pass.student_id != profile.id:
        flash("Access denied.", "danger")
        return redirect(url_for("gate_pass.index"))
    
    try:
        services.cancel_gate_pass(pass_id, current_user.id, "Cancelled by student")
        flash("Gate pass cancelled successfully.", "success")
    except ValueError as e:
        flash(str(e), "danger")
    
    return redirect(url_for("gate_pass.index"))


# ============ Approval Routes (Warden/Admin) ============

@gate_pass_bp.route("/pending")
@require_permission("gate_pass.approve")
def pending():
    """View pending gate passes for review"""
    gate_passes = services.get_pending_gate_passes()
    return render_template("gate_pass/admin/pending.html", gate_passes=gate_passes)


@gate_pass_bp.route("/<int:pass_id>/review", methods=["GET", "POST"])
@require_permission("gate_pass.approve")
def review(pass_id):
    """Review gate pass request"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    if gate_pass.status != "pending":
        flash("This gate pass has already been reviewed.", "warning")
        return redirect(url_for("gate_pass.view", pass_id=pass_id))
    
    form = GatePassReviewForm()
    
    if form.validate_on_submit():
        try:
            services.review_gate_pass(
                pass_id,
                current_user.id,
                form.status.data,
                form.review_notes.data
            )
            flash(f"Gate pass {form.status.data}.", "success")
            return redirect(url_for("gate_pass.pending"))
        except Exception as e:
            flash(f"Error reviewing gate pass: {str(e)}", "danger")
    
    return render_template("gate_pass/admin/review.html", form=form, gate_pass=gate_pass)


@gate_pass_bp.route("/active")
@require_permission("gate_pass.view_all")
def active():
    """View active gate passes"""
    gate_passes = services.get_active_gate_passes()
    return render_template("gate_pass/admin/active.html", gate_passes=gate_passes)


@gate_pass_bp.route("/overdue")
@require_permission("gate_pass.view_all")
def overdue():
    """View overdue gate passes"""
    gate_passes = services.get_overdue_gate_passes()
    return render_template("gate_pass/admin/overdue.html", gate_passes=gate_passes)


@gate_pass_bp.route("/all")
@require_permission("gate_pass.view_all")
def all_passes():
    """View all gate passes with exit/entry tracking"""
    # Get all gate passes except pending/rejected
    gate_passes = GatePass.query.filter(
        GatePass.status.in_(['approved', 'active', 'overdue', 'completed'])
    ).order_by(GatePass.created_at.desc()).limit(100).all()
    
    return render_template("gate_pass/admin/all_passes.html", gate_passes=gate_passes)


# ============ Security Routes (QR Scanning) ============

@gate_pass_bp.route("/scan")
@require_permission("gate_pass.scan")
def scan():
    """QR code scanning interface"""
    return render_template("gate_pass/security/scan.html")


@gate_pass_bp.route("/scan/exit", methods=["POST"])
@require_permission("gate_pass.scan")
def scan_exit():
    """Record exit via QR scan or OTP"""
    form = QRScanForm()
    
    if form.validate_on_submit():
        try:
            gate_pass = services.scan_exit(form.qr_code.data, current_user.id)
            return jsonify({
                "success": True,
                "message": "Exit recorded successfully",
                "student": gate_pass.student.user.full_name,
                "destination": gate_pass.destination,
                "expected_return": gate_pass.expected_return_date.strftime("%d %b %Y %I:%M %p"),
                "otp_code": gate_pass.otp_code or ""  # Add OTP code for entry
            })
        except ValueError as e:
            return jsonify({"success": False, "message": str(e)}), 400
        except Exception as e:
            return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500
    
    # Return form errors if validation failed
    errors = []
    for field, field_errors in form.errors.items():
        for error in field_errors:
            errors.append(f"{field}: {error}")
    
    return jsonify({"success": False, "message": "Validation error: " + "; ".join(errors) if errors else "Invalid request"}), 400


@gate_pass_bp.route("/scan/entry", methods=["POST"])
@require_permission("gate_pass.scan")
def scan_entry():
    """Record entry via QR scan or OTP"""
    form = QRScanForm()
    
    if form.validate_on_submit():
        try:
            gate_pass = services.scan_entry(form.qr_code.data, current_user.id)
            
            # Check if overdue (ensure both datetimes are timezone-aware)
            entry_time = gate_pass.entry_time
            expected_return = gate_pass.expected_return_date
            
            # Ensure both have timezone info for comparison
            if entry_time.tzinfo is None:
                entry_time = entry_time.replace(tzinfo=timezone.utc)
            if expected_return.tzinfo is None:
                expected_return = expected_return.replace(tzinfo=timezone.utc)
            
            was_overdue = entry_time > expected_return
            
            return jsonify({
                "success": True,
                "message": "Entry recorded successfully",
                "student": gate_pass.student.user.full_name,
                "was_overdue": was_overdue,
                "exit_time": gate_pass.exit_time.strftime("%d %b %Y %I:%M %p"),
                "entry_time": gate_pass.entry_time.strftime("%d %b %Y %I:%M %p")
            })
        except ValueError as e:
            return jsonify({"success": False, "message": str(e)}), 400
        except Exception as e:
            return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500
    
    # Return form errors if validation failed
    errors = []
    for field, field_errors in form.errors.items():
        for error in field_errors:
            errors.append(f"{field}: {error}")
    
    return jsonify({"success": False, "message": "Validation error: " + "; ".join(errors) if errors else "Invalid request"}), 400


# ============ API Routes ============

@gate_pass_bp.route("/api/history")
@require_permission("gate_pass.apply")
def api_history():
    """Get student gate pass history (API)"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        return jsonify({"error": "Profile not found"}), 404
    
    gate_passes = GatePass.query.filter_by(student_id=profile.id).order_by(
        GatePass.created_at.desc()
    ).all()
    
    return jsonify({
        "gate_passes": [{
            "id": gp.id,
            "purpose": gp.purpose,
            "destination": gp.destination,
            "status": gp.status,
            "departure_date": gp.departure_date.isoformat(),
            "expected_return_date": gp.expected_return_date.isoformat(),
            "created_at": gp.created_at.isoformat()
        } for gp in gate_passes]
    })


@gate_pass_bp.route("/<int:pass_id>/generate-entry-otp", methods=["POST"])
@require_permission("gate_pass.apply")
def generate_entry_otp(pass_id):
    """Generate entry OTP when student clicks 'I'm at Gate' button"""
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        return jsonify({"success": False, "message": "Profile not found"}), 404
    
    try:
        gate_pass = services.generate_entry_otp(pass_id, profile.id)
        
        return jsonify({
            "success": True,
            "message": "Entry OTP generated successfully",
            "entry_otp_code": gate_pass.entry_otp_code
        })
    except ValueError as e:
        return jsonify({"success": False, "message": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500
