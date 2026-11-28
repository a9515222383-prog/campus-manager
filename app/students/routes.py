from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_required, current_user
from functools import wraps
from app.students import students_bp
from app.students.forms import StudentProfileForm, RoomSearchForm, RoomAllocationForm, TransferRequestForm, TransferReviewForm
from app.students import services
from app.models.student import StudentProfile, RoomAllocation, RoomTransferRequest
from app.models.hostel import Hostel, Room, Bed
from app.models.user import User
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



# ============ Warden Student Management ============

@students_bp.route("/manage")
@require_permission("students.manage")
def manage_students():
    """Warden view to manage all student profiles"""
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()
    department = request.args.get("department", "").strip()
    year = request.args.get("year", type=int)
    
    query = StudentProfile.query.join(User)
    
    if search:
        query = query.filter(
            db.or_(
                StudentProfile.roll_number.ilike(f"%{search}%"),
                User.first_name.ilike(f"%{search}%"),
                User.last_name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%")
            )
        )
    
    if department:
        query = query.filter(StudentProfile.department == department)
    
    if year:
        query = query.filter(StudentProfile.year == year)
    
    pagination = query.order_by(StudentProfile.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Get unique departments for filter
    departments = db.session.query(StudentProfile.department).distinct().filter(
        StudentProfile.department.isnot(None)
    ).all()
    departments = [d[0] for d in departments if d[0]]
    
    # Statistics
    total_students = StudentProfile.query.count()
    active_students = StudentProfile.query.join(User).filter(User.is_active == True).count()
    
    stats = {
        "total": total_students,
        "active": active_students,
        "with_allocation": RoomAllocation.query.filter_by(status="active").count()
    }
    
    return render_template("students/manage_list.html",
                         students=pagination.items,
                         pagination=pagination,
                         departments=departments,
                         search=search,
                         department=department,
                         year=year,
                         stats=stats)


@students_bp.route("/manage/create", methods=["GET", "POST"])
@require_permission("students.manage")
def manage_create():
    """Warden creates a new student profile"""
    from app.admin.forms import UserCreateForm
    from app.admin import services as admin_services
    
    user_form = UserCreateForm()
    profile_form = StudentProfileForm()
    
    # Set role choices - only student role
    from app.models.user import Role
    student_role = Role.query.filter_by(name="student").first()
    if not student_role:
        flash("Student role not found in system. Please contact administrator.", "danger")
        return redirect(url_for("students.manage_students"))
    
    if request.method == "POST" and user_form.validate() and profile_form.validate():
        try:
            # Create user account with student role
            user = admin_services.create_user(
                user_form.data,
                [student_role.id],
                current_user.id
            )
            
            # Create student profile
            services.create_student_profile(
                user.id,
                profile_form.data,
                request.files
            )
            
            flash(f"Student {user.full_name} created successfully!", "success")
            return redirect(url_for("students.manage_students"))
        except Exception as e:
            db.session.rollback()
            flash(f"Error creating student: {str(e)}", "danger")
    
    return render_template("students/manage_create.html",
                         user_form=user_form,
                         profile_form=profile_form)


@students_bp.route("/manage/<int:student_id>/edit", methods=["GET", "POST"])
@require_permission("students.manage")
def manage_edit(student_id):
    """Warden edits a student profile"""
    profile = StudentProfile.query.get_or_404(student_id)
    user = profile.user
    
    from app.admin.forms import UserEditForm
    from app.admin import services as admin_services
    
    user_form = UserEditForm(original_user=user, obj=user)
    profile_form = StudentProfileForm(obj=profile)
    
    # Remove role field for editing - keep them as student
    delattr(user_form, 'roles')
    
    if request.method == "POST":
        if user_form.validate() and profile_form.validate():
            try:
                # Update user details (keep student role)
                user.first_name = user_form.first_name.data
                user.last_name = user_form.last_name.data
                user.email = user_form.email.data
                user.phone = user_form.phone.data
                user.is_active = user_form.is_active.data
                
                # Update student profile
                services.update_student_profile(profile, profile_form.data, request.files)
                
                db.session.commit()
                flash(f"Student {user.full_name} updated successfully!", "success")
                return redirect(url_for("students.manage_students"))
            except Exception as e:
                db.session.rollback()
                flash(f"Error updating student: {str(e)}", "danger")
    
    return render_template("students/manage_edit.html",
                         user_form=user_form,
                         profile_form=profile_form,
                         profile=profile,
                         user=user)


@students_bp.route("/manage/<int:student_id>/view")
@require_permission("students.manage")
def manage_view(student_id):
    """Warden views a student profile"""
    profile = StudentProfile.query.get_or_404(student_id)
    
    # Get additional info
    current_allocation = RoomAllocation.query.filter_by(
        student_id=student_id,
        status="active"
    ).first()
    
    gate_passes = profile.gate_passes[:5]  # Recent 5 gate passes
    
    return render_template("students/manage_view.html",
                         profile=profile,
                         current_allocation=current_allocation,
                         gate_passes=gate_passes)


@students_bp.route("/manage/<int:student_id>/delete", methods=["POST"])
@require_permission("students.manage")
def manage_delete(student_id):
    """Warden deletes a student profile"""
    profile = StudentProfile.query.get_or_404(student_id)
    user = profile.user
    
    try:
        # Check if student has active allocation
        active_allocation = RoomAllocation.query.filter_by(
            student_id=student_id,
            status="active"
        ).first()
        
        if active_allocation:
            flash("Cannot delete student with active room allocation. Please deallocate first.", "danger")
            return redirect(url_for("students.manage_students"))
        
        # Delete profile and user
        student_name = user.full_name
        db.session.delete(profile)
        db.session.delete(user)
        db.session.commit()
        
        from app.models.audit import AuditLog
        AuditLog.log_action("student_profile", "delete", student_id, current_user.id)
        
        flash(f"Student {student_name} deleted successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting student: {str(e)}", "danger")
    
    return redirect(url_for("students.manage_students"))



@students_bp.route("/my-fees")
@login_required
def my_fees():
    """Student's fees and payment page."""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.dashboard"))
    
    from app.models import Invoice
    
    # Get all invoices for this student
    all_invoices = Invoice.query.filter_by(student_id=current_user.student_profile.id).order_by(Invoice.invoice_date.desc()).all()
    
    # Separate pending and overdue
    pending_invoices = [inv for inv in all_invoices if inv.status == 'pending']
    overdue_invoices = [inv for inv in all_invoices if inv.status == 'overdue']
    
    # Calculate stats
    total_due = sum(inv.balance_due for inv in all_invoices if inv.status in ['pending', 'overdue', 'partial'])
    total_paid = sum(inv.paid_amount for inv in all_invoices)
    pending_count = len([inv for inv in all_invoices if inv.status in ['pending', 'partial']])
    overdue_count = len(overdue_invoices)
    
    stats = {
        'total_due': total_due,
        'total_paid': total_paid,
        'pending_count': pending_count,
        'overdue_count': overdue_count
    }
    
    return render_template("students/my_fees.html",
                          all_invoices=all_invoices,
                          pending_invoices=pending_invoices,
                          overdue_invoices=overdue_invoices,
                          stats=stats)


@students_bp.route("/pay-invoice/<int:invoice_id>", methods=["GET", "POST"])
@login_required
def pay_invoice(invoice_id):
    """Online payment page for an invoice."""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.dashboard"))
    
    from app.models import Invoice, Payment
    from app.students.forms import OnlinePaymentForm
    from datetime import datetime
    
    invoice = Invoice.query.get_or_404(invoice_id)
    
    # Verify this invoice belongs to the current student
    if invoice.student_id != current_user.student_profile.id:
        flash("You can only pay your own invoices.", "danger")
        return redirect(url_for("students.my_fees"))
    
    # Check if invoice is already fully paid
    if invoice.balance_due <= 0:
        flash("This invoice is already fully paid.", "info")
        return redirect(url_for("students.my_fees"))
    
    form = OnlinePaymentForm()
    
    if form.validate_on_submit():
        # Convert amount to paise
        amount_rupees = form.amount.data
        amount_paise = amount_rupees * 100
        
        # Validate amount
        if amount_paise > invoice.balance_due:
            flash("Payment amount cannot exceed balance due.", "danger")
            return render_template("students/pay_invoice.html", invoice=invoice, form=form)
        
        if amount_paise <= 0:
            flash("Invalid payment amount.", "danger")
            return render_template("students/pay_invoice.html", invoice=invoice, form=form)
        
        # Generate payment number
        from app.finance.services import generate_payment_number
        
        # Create payment record
        payment = Payment(
            payment_number=generate_payment_number(),
            invoice_id=invoice.id,
            amount=amount_paise,
            payment_method=form.payment_method.data,
            transaction_id=f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}{current_user.id}",  # Simulated transaction ID
            received_by=current_user.id,  # In production, this would be accounts staff
            notes=form.notes.data or f"Online payment by student {current_user.full_name}"
        )
        
        # Update invoice
        invoice.paid_amount += amount_paise
        
        # Update status
        if invoice.paid_amount >= invoice.total_amount:
            invoice.status = "paid"
        elif invoice.paid_amount > 0:
            invoice.status = "partial"
        
        db.session.add(payment)
        db.session.commit()
        
        # Store payment details in session for success page
        session['payment_success'] = {
            'payment_number': payment.payment_number,
            'amount': amount_rupees,
            'invoice_number': invoice.invoice_number,
            'payment_method': form.payment_method.data,
            'transaction_id': payment.transaction_id
        }
        
        return redirect(url_for("students.payment_success"))
    
    return render_template("students/pay_invoice.html", invoice=invoice, form=form)


@students_bp.route("/payment-success")
@login_required
def payment_success():
    """Payment success page with congratulations message."""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.dashboard"))
    
    # Get payment details from session
    payment_data = session.pop('payment_success', None)
    
    if not payment_data:
        flash("No payment information found.", "warning")
        return redirect(url_for("students.my_fees"))
    
    return render_template("students/payment_success.html", payment=payment_data)


@students_bp.route("/upi-payment/<int:invoice_id>")
@login_required
def upi_payment(invoice_id):
    """Dedicated UPI payment page with Razorpay integration."""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.dashboard"))
    
    from app.models import Invoice
    from app.services.payment_gateway import get_payment_gateway
    from flask import current_app
    
    invoice = Invoice.query.get_or_404(invoice_id)
    
    # Verify this invoice belongs to the current student
    if invoice.student_id != current_user.student_profile.id:
        flash("You can only pay your own invoices.", "danger")
        return redirect(url_for("students.my_fees"))
    
    # Check if invoice is already fully paid
    if invoice.balance_due <= 0:
        flash("This invoice is already fully paid.", "info")
        return redirect(url_for("students.my_fees"))
    
    # Check if Razorpay is configured
    razorpay_enabled = bool(current_app.config.get('RAZORPAY_KEY_ID')) and bool(current_app.config.get('RAZORPAY_KEY_SECRET'))
    
    # Note: Razorpay UPI Payment Links don't work in test mode
    # We'll use manual QR for testing, Razorpay for production
    # Only try Razorpay if keys start with 'rzp_live' (not 'rzp_test')
    is_live_mode = False
    if razorpay_enabled:
        key_id = current_app.config.get('RAZORPAY_KEY_ID', '')
        is_live_mode = key_id.startswith('rzp_live')
    
    if razorpay_enabled and is_live_mode:
        # Create Razorpay payment link
        gateway = get_payment_gateway()
        
        # Get student details
        student_email = current_user.email
        student_phone = current_user.phone or invoice.student.parent_phone
        
        # Create payment link with balance due amount
        payment_result = gateway.create_payment_link(
            invoice,
            invoice.balance_due,
            student_email,
            student_phone
        )
        
        if payment_result['success']:
            # Store payment link ID in session
            session['payment_link_id'] = payment_result['payment_link_id']
            session['invoice_id'] = invoice.id
            
            return render_template("students/upi_payment.html", 
                                 invoice=invoice,
                                 payment_link=payment_result,
                                 razorpay_enabled=True)
        else:
            flash(f"Failed to create payment link: {payment_result.get('error', 'Unknown error')}", "danger")
            # Fall back to manual QR code
            razorpay_enabled = False
    
    # Manual QR code mode (fallback or when Razorpay not configured)
    return render_template("students/upi_payment.html", 
                         invoice=invoice,
                         razorpay_enabled=False)


@students_bp.route("/confirm-upi-payment/<int:invoice_id>", methods=["POST"])
@login_required
def confirm_upi_payment(invoice_id):
    """Confirm UPI payment and create payment record."""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.dashboard"))
    
    from app.models import Invoice, Payment
    from datetime import datetime
    from app.finance.services import generate_payment_number
    
    invoice = Invoice.query.get_or_404(invoice_id)
    
    # Verify this invoice belongs to the current student
    if invoice.student_id != current_user.student_profile.id:
        flash("You can only pay your own invoices.", "danger")
        return redirect(url_for("students.my_fees"))
    
    # Check if invoice is already fully paid
    if invoice.balance_due <= 0:
        flash("This invoice is already fully paid.", "info")
        return redirect(url_for("students.my_fees"))
    
    # Get amount from form (allow partial payment)
    try:
        amount_rupees = float(request.form.get('amount', invoice.balance_due / 100))
        amount_paise = int(amount_rupees * 100)
    except (ValueError, TypeError):
        amount_paise = invoice.balance_due
        amount_rupees = amount_paise / 100
    
    # Validate amount
    if amount_paise < 100:  # Minimum ₹1
        flash("Minimum payment amount is ₹1", "danger")
        return redirect(url_for("students.upi_payment", invoice_id=invoice_id))
    
    if amount_paise > invoice.balance_due:
        flash("Payment amount cannot exceed balance due.", "danger")
        return redirect(url_for("students.upi_payment", invoice_id=invoice_id))
    
    # Create payment record
    payment = Payment(
        payment_number=generate_payment_number(),
        invoice_id=invoice.id,
        amount=amount_paise,
        payment_method="upi",
        transaction_id=f"UPI{datetime.now().strftime('%Y%m%d%H%M%S')}{current_user.id}",
        received_by=current_user.id,
        notes=f"UPI payment ₹{amount_rupees} by student {current_user.full_name}"
    )
    
    # Update invoice
    invoice.paid_amount += amount_paise
    
    # Update status
    if invoice.paid_amount >= invoice.total_amount:
        invoice.status = "paid"
    elif invoice.paid_amount > 0:
        invoice.status = "partial"
    
    db.session.add(payment)
    db.session.commit()
    
    # Store payment details in session for success page
    session['payment_success'] = {
        'payment_number': payment.payment_number,
        'amount': amount_rupees,
        'invoice_number': invoice.invoice_number,
        'payment_method': 'upi',
        'transaction_id': payment.transaction_id,
        'remaining_balance': invoice.balance_due / 100
    }
    
    return redirect(url_for("students.payment_success"))


@students_bp.route("/payment-webhook", methods=["POST"])
def payment_webhook():
    """Razorpay webhook for automatic payment verification"""
    from app.services.payment_gateway import get_payment_gateway
    from app.models import Invoice, Payment
    from app.finance.services import generate_payment_number
    from datetime import datetime
    import json
    
    # Get webhook data
    payload = request.get_data(as_text=True)
    signature = request.headers.get('X-Razorpay-Signature', '')
    
    # Verify signature
    gateway = get_payment_gateway()
    if not gateway.verify_webhook_signature(payload, signature):
        return {'status': 'error', 'message': 'Invalid signature'}, 400
    
    try:
        # Parse webhook data
        data = json.loads(payload)
        event = data.get('event')
        
        if event == 'payment_link.paid':
            # Payment successful via payment link
            payment_link_entity = data['payload']['payment_link']['entity']
            payment_entity = data['payload']['payment']['entity']
            
            # Extract invoice ID from notes
            invoice_id = payment_link_entity.get('notes', {}).get('invoice_id')
            if not invoice_id:
                return {'status': 'error', 'message': 'No invoice ID in notes'}, 400
            
            # Get invoice
            invoice = Invoice.query.get(int(invoice_id))
            if not invoice:
                return {'status': 'error', 'message': 'Invoice not found'}, 404
            
            # Check if payment already recorded (prevent duplicates)
            existing_payment = Payment.query.filter_by(
                transaction_id=payment_entity['id']
            ).first()
            
            if existing_payment:
                return {'status': 'success', 'message': 'Already processed'}, 200
            
            # Create payment record
            payment = Payment(
                payment_number=generate_payment_number(),
                invoice_id=invoice.id,
                amount=payment_entity['amount'],  # Already in paise
                payment_method='upi',
                transaction_id=payment_entity['id'],
                received_by=invoice.student.user_id,
                notes=f"Razorpay automatic payment - {payment_entity.get('method', 'UPI')}"
            )
            
            # Update invoice
            invoice.paid_amount += payment_entity['amount']
            
            if invoice.paid_amount >= invoice.total_amount:
                invoice.status = 'paid'
            elif invoice.paid_amount > 0:
                invoice.status = 'partial'
            
            db.session.add(payment)
            db.session.commit()
            
            return {'status': 'success', 'payment_id': payment.id}, 200
        
        elif event == 'payment.captured':
            # Direct payment captured (alternative event)
            payment_entity = data['payload']['payment']['entity']
            
            # Extract invoice ID from notes
            invoice_id = payment_entity.get('notes', {}).get('invoice_id')
            if not invoice_id:
                return {'status': 'success', 'message': 'No invoice ID, skipping'}, 200
            
            # Get invoice
            invoice = Invoice.query.get(int(invoice_id))
            if not invoice:
                return {'status': 'error', 'message': 'Invoice not found'}, 404
            
            # Check if payment already recorded
            existing_payment = Payment.query.filter_by(
                transaction_id=payment_entity['id']
            ).first()
            
            if existing_payment:
                return {'status': 'success', 'message': 'Already processed'}, 200
            
            # Create payment record
            payment = Payment(
                payment_number=generate_payment_number(),
                invoice_id=invoice.id,
                amount=payment_entity['amount'],
                payment_method='upi',
                transaction_id=payment_entity['id'],
                received_by=invoice.student.user_id,
                notes=f"Razorpay payment - {payment_entity.get('method', 'UPI')}"
            )
            
            # Update invoice
            invoice.paid_amount += payment_entity['amount']
            
            if invoice.paid_amount >= invoice.total_amount:
                invoice.status = 'paid'
            elif invoice.paid_amount > 0:
                invoice.status = 'partial'
            
            db.session.add(payment)
            db.session.commit()
            
            return {'status': 'success', 'payment_id': payment.id}, 200
        
        # Other events - acknowledge but don't process
        return {'status': 'success', 'message': f'Event {event} received'}, 200
        
    except Exception as e:
        db.session.rollback()
        return {'status': 'error', 'message': str(e)}, 500


@students_bp.route("/payment-callback/<int:invoice_id>")
@login_required
def payment_callback(invoice_id):
    """Handle payment callback after Razorpay payment"""
    from app.models import Invoice, Payment
    
    # Get payment details from query params
    razorpay_payment_id = request.args.get('razorpay_payment_id')
    razorpay_payment_link_id = request.args.get('razorpay_payment_link_id')
    razorpay_payment_link_status = request.args.get('razorpay_payment_link_status')
    
    invoice = Invoice.query.get_or_404(invoice_id)
    
    # Verify invoice belongs to current student
    if invoice.student_id != current_user.student_profile.id:
        flash("Access denied.", "danger")
        return redirect(url_for("students.my_fees"))
    
    if razorpay_payment_link_status == 'paid' and razorpay_payment_id:
        # Payment successful - look for payment record (created by webhook)
        # Wait a moment for webhook to process (it might be slightly delayed)
        import time
        max_attempts = 5
        for attempt in range(max_attempts):
            payment = Payment.query.filter_by(transaction_id=razorpay_payment_id).first()
            if payment:
                # Payment found! Show success page
                session['payment_success'] = {
                    'payment_number': payment.payment_number,
                    'amount': payment.amount / 100,
                    'invoice_number': invoice.invoice_number,
                    'payment_method': 'upi',
                    'transaction_id': payment.transaction_id,
                    'remaining_balance': invoice.balance_due / 100
                }
                return redirect(url_for("students.payment_success"))
            
            # Wait and retry (webhook might be processing)
            if attempt < max_attempts - 1:
                time.sleep(1)
        
        # Payment not found after retries - show pending message
        flash("Payment is being processed. Please check back in a moment.", "info")
        return redirect(url_for("students.my_fees"))
    
    else:
        # Payment failed or cancelled
        flash("Payment was not completed. Please try again.", "warning")
        return redirect(url_for("students.my_fees"))


@students_bp.route("/check-payment-status/<int:invoice_id>")
@login_required
def check_payment_status(invoice_id):
    """AJAX endpoint to check if payment is completed"""
    from app.models import Invoice
    
    invoice = Invoice.query.get_or_404(invoice_id)
    
    # Verify invoice belongs to current student
    if invoice.student_id != current_user.student_profile.id:
        return {'error': 'Access denied'}, 403
    
    return {
        'paid': invoice.status == 'paid',
        'status': invoice.status,
        'balance_due': invoice.balance_due / 100
    }


@students_bp.route("/manage-fees")
@login_required
@require_permission("students.manage")
def manage_fees():
    """Warden page to manage student fees/invoices."""
    from app.models import Invoice, StudentProfile
    from datetime import datetime, timedelta
    from sqlalchemy import or_
    
    page = request.args.get("page", 1, type=int)
    status_filter = request.args.get("status")
    search = request.args.get("search", "").strip()
    
    # Base query
    query = Invoice.query.join(Invoice.student).join(StudentProfile.user)
    
    # Apply filters
    if status_filter:
        query = query.filter(Invoice.status == status_filter)
    
    if search:
        query = query.filter(
            or_(
                User.full_name.ilike(f"%{search}%"),
                StudentProfile.roll_number.ilike(f"%{search}%")
            )
        )
    
    # Paginate
    pagination = query.order_by(Invoice.invoice_date.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    invoices = pagination.items
    
    # Calculate stats
    all_invoices = Invoice.query.all()
    this_month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    stats = {
        'pending_amount': sum(inv.balance_due for inv in all_invoices if inv.status in ['pending', 'partial']),
        'pending_count': len([inv for inv in all_invoices if inv.status in ['pending', 'partial']]),
        'overdue_amount': sum(inv.balance_due for inv in all_invoices if inv.status == 'overdue'),
        'overdue_count': len([inv for inv in all_invoices if inv.status == 'overdue']),
        'collected_amount': sum(
            pay.amount for inv in all_invoices for pay in inv.payments 
            if pay.payment_date >= this_month_start
        ),
        'total_students': StudentProfile.query.count()
    }
    
    return render_template("students/manage_fees.html",
                          invoices=invoices,
                          pagination=pagination,
                          stats=stats)


@students_bp.route("/create-invoice", methods=["GET", "POST"])
@login_required
@require_permission("students.manage")
def create_student_invoice():
    """Warden creates invoice for a student."""
    from app.finance.forms import InvoiceForm
    from app.finance.services import create_invoice
    from app.models import StudentProfile
    
    form = InvoiceForm()
    
    # Populate student choices - get all students and sort in Python
    students = StudentProfile.query.join(StudentProfile.user).all()
    students_sorted = sorted(students, key=lambda s: s.user.full_name if s.user and s.user.full_name else "")
    form.student_id.choices = [(s.id, f"{s.user.full_name} - {s.roll_number}") for s in students_sorted]
    
    if form.validate_on_submit():
        # Get line items from form
        descriptions = request.form.getlist("description[]")
        item_types = request.form.getlist("item_type[]")
        quantities = request.form.getlist("quantity[]")
        unit_prices = request.form.getlist("unit_price[]")
        
        # Build line items list
        line_items = []
        for i in range(len(descriptions)):
            if descriptions[i].strip():  # Only add non-empty items
                line_items.append({
                    "description": descriptions[i],
                    "item_type": item_types[i],
                    "quantity": int(quantities[i]),
                    "unit_price": int(unit_prices[i])
                })
        
        if not line_items:
            flash("Please add at least one line item", "danger")
            return render_template("students/create_invoice.html", form=form)
        
        # Create invoice
        invoice = create_invoice(
            student_id=form.student_id.data,
            due_date=form.due_date.data,
            line_items=line_items,
            notes=form.notes.data
        )
        
        flash(f"Invoice {invoice.invoice_number} created successfully!", "success")
        return redirect(url_for("students.manage_fees"))
    
    return render_template("students/create_invoice.html", form=form)
