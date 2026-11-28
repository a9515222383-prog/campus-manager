"""Finance routes for HostelOS."""
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.finance import finance_bp
from app.finance.forms import InvoiceForm, PaymentForm, FeeStructureForm
from app.finance.services import (
    create_invoice, record_payment, get_student_invoices,
    get_pending_invoices, get_invoice_stats, create_fee_structure,
    get_active_fee_structure
)
from app.models import Invoice, Payment, FeeStructure, StudentProfile, Hostel
from app.auth.services import require_permission


@finance_bp.route("/")
@login_required
@require_permission("finance.view")
def index():
    """Finance dashboard."""
    stats = get_invoice_stats()
    pending_invoices = get_pending_invoices()[:10]  # Recent 10
    
    return render_template("finance/index.html", 
                          stats=stats,
                          pending_invoices=pending_invoices)


@finance_bp.route("/invoices")
@login_required
@require_permission("finance.view")
def invoice_list():
    """List all invoices."""
    page = request.args.get("page", 1, type=int)
    status = request.args.get("status")
    
    query = Invoice.query
    
    if status:
        query = query.filter_by(status=status)
    
    invoices = query.order_by(Invoice.invoice_date.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template("finance/invoices.html", invoices=invoices, status=status)


@finance_bp.route("/invoices/<int:id>")
@login_required
def invoice_detail(id):
    """View invoice details."""
    invoice = Invoice.query.get_or_404(id)
    
    # Check permission
    if current_user.has_permission("finance.view"):
        pass  # Admin/accountant can view all
    elif hasattr(current_user, "student_profile") and current_user.student_profile and current_user.student_profile.id == invoice.student_id:
        pass  # Student can view own invoice
    else:
        abort(403)
    
    return render_template("finance/invoice_detail.html", invoice=invoice)


@finance_bp.route("/invoices/create", methods=["GET", "POST"])
@login_required
@require_permission("finance.manage")
def create_invoice_route():
    """Create new invoice."""
    form = InvoiceForm()
    
    # Populate student choices
    students = StudentProfile.query.join(StudentProfile.user).all()
    form.student_id.choices = [(s.id, f"{s.user.full_name} - {s.roll_number}") for s in students]
    
    if form.validate_on_submit():
        # Get line items from session or form (simplified - in real app, use dynamic form)
        line_items = request.form.getlist("line_items")  # Would be handled better
        
        invoice = create_invoice(
            student_id=form.student_id.data,
            due_date=form.due_date.data,
            line_items=[],  # Simplified
            notes=form.notes.data
        )
        
        flash("Invoice created successfully!", "success")
        return redirect(url_for("finance.invoice_detail", id=invoice.id))
    
    return render_template("finance/invoice_create.html", form=form)


@finance_bp.route("/payments/<int:invoice_id>", methods=["GET", "POST"])
@login_required
@require_permission("finance.manage")
def record_payment_route(invoice_id):
    """Record payment for an invoice."""
    invoice = Invoice.query.get_or_404(invoice_id)
    form = PaymentForm()
    form.invoice_id.data = invoice_id
    
    if form.validate_on_submit():
        payment = record_payment(
            invoice_id=invoice_id,
            amount=form.amount.data,
            payment_method=form.payment_method.data,
            transaction_id=form.transaction_id.data,
            notes=form.notes.data
        )
        
        flash(f"Payment recorded successfully! Receipt: {payment.payment_number}", "success")
        return redirect(url_for("finance.invoice_detail", id=invoice_id))
    
    return render_template("finance/payment_form.html", form=form, invoice=invoice)


@finance_bp.route("/fee-structures")
@login_required
@require_permission("finance.manage")
def fee_structure_list():
    """List fee structures."""
    fee_structures = FeeStructure.query.filter_by(is_active=True).all()
    return render_template("finance/fee_structures.html", fee_structures=fee_structures)


@finance_bp.route("/fee-structures/create", methods=["GET", "POST"])
@login_required
@require_permission("finance.manage")
def create_fee_structure_route():
    """Create fee structure."""
    form = FeeStructureForm()
    
    # Populate hostel choices
    hostels = Hostel.query.all()
    form.hostel_id.choices = [(0, "-- Select Hostel --")] + [(h.id, h.name) for h in hostels]
    
    if not hostels:
        flash("No hostels found. Please create a hostel first before adding fee structures.", "warning")
        return redirect(url_for("finance.index"))
    
    if form.validate_on_submit():
        if form.hostel_id.data == 0:
            flash("Please select a hostel.", "error")
            return render_template("finance/fee_structure_form.html", form=form, hostels=hostels)
        
        fee_structure = create_fee_structure(
            hostel_id=form.hostel_id.data,
            room_type=form.room_type.data,
            monthly_rent=form.monthly_rent.data,
            security_deposit=form.security_deposit.data,
            admission_fee=form.admission_fee.data,
            maintenance_fee=form.maintenance_fee.data,
            effective_from=form.effective_from.data
        )
        
        flash("Fee structure created successfully!", "success")
        return redirect(url_for("finance.fee_structure_list"))
    
    return render_template("finance/fee_structure_form_simple.html", form=form, hostels=hostels)


@finance_bp.route("/my-invoices")
@login_required
def my_invoices():
    """Student's own invoices."""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.index"))
    
    invoices = get_student_invoices(current_user.student_profile.id)
    stats = get_invoice_stats(current_user.student_profile.id)
    
    return render_template("finance/my_invoices.html", invoices=invoices, stats=stats)
