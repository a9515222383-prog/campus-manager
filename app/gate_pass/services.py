from app.extensions import db
from app.models.gate_pass import GatePass, GatePassLog
from app.models.audit import AuditLog
from datetime import datetime, timezone


def create_gate_pass(student_id, form_data, creator_id):
    """Create a new gate pass request"""
    gate_pass = GatePass(
        student_id=student_id,
        purpose=form_data.get("purpose"),
        destination=form_data.get("destination"),
        departure_date=form_data.get("departure_date"),
        expected_return_date=form_data.get("expected_return_date"),
        emergency_contact=form_data.get("emergency_contact"),
        remarks=form_data.get("remarks"),
        status="pending"
    )
    
    db.session.add(gate_pass)
    db.session.flush()
    
    # Log action
    log = GatePassLog(
        gate_pass_id=gate_pass.id,
        action="created",
        performed_by=creator_id,
        notes="Gate pass request created"
    )
    db.session.add(log)
    
    # Audit
    AuditLog.log_action("gate_pass", "create", gate_pass.id, creator_id)
    
    db.session.commit()
    return gate_pass


def review_gate_pass(gate_pass_id, reviewer_id, status, notes=None):
    """Approve or reject a gate pass"""
    gate_pass = GatePass.query.get(gate_pass_id)
    if not gate_pass:
        raise ValueError("Gate pass not found")
    
    if gate_pass.status != "pending":
        raise ValueError("Only pending gate passes can be reviewed")
    
    gate_pass.status = status
    gate_pass.reviewed_by = reviewer_id
    gate_pass.review_notes = notes
    gate_pass.reviewed_at = datetime.now(timezone.utc)
    
    # Generate QR code if approved
    if status == "approved":
        gate_pass.generate_qr_code()
        gate_pass.generate_otp_code()
    
    # Log action
    log = GatePassLog(
        gate_pass_id=gate_pass.id,
        action=status,
        performed_by=reviewer_id,
        notes=notes
    )
    db.session.add(log)
    
    # Audit
    AuditLog.log_action("gate_pass", "review", gate_pass.id, reviewer_id)
    
    db.session.commit()
    return gate_pass


def scan_exit(qr_code, scanner_id):
    """Record student exit via QR scan or OTP code"""
    # Check if it's a 6-digit OTP or full QR code
    if len(qr_code) == 6 and qr_code.isdigit():
        gate_pass = GatePass.query.filter_by(otp_code=qr_code).first()
    else:
        gate_pass = GatePass.query.filter_by(qr_code=qr_code).first()
    
    if not gate_pass:
        raise ValueError("Invalid QR code")
    
    if gate_pass.status != "approved":
        raise ValueError("Gate pass is not approved")
    
    if gate_pass.exit_time:
        raise ValueError("Exit already recorded")
    
    gate_pass.status = "active"
    gate_pass.exit_time = datetime.now(timezone.utc)
    gate_pass.exit_scanned_by = scanner_id
    
    # Log action
    log = GatePassLog(
        gate_pass_id=gate_pass.id,
        action="exit",
        performed_by=scanner_id,
        notes="Student exited hostel"
    )
    db.session.add(log)
    
    # Audit
    AuditLog.log_action("gate_pass", "exit", gate_pass.id, scanner_id)
    
    db.session.commit()
    return gate_pass


def scan_entry(qr_code, scanner_id):
    """Record student entry via QR scan or OTP code"""
    # Check if it's a 6-digit OTP or full QR code
    if len(qr_code) == 6 and qr_code.isdigit():
        gate_pass = GatePass.query.filter_by(otp_code=qr_code).first()
    else:
        gate_pass = GatePass.query.filter_by(qr_code=qr_code).first()
    
    if not gate_pass:
        raise ValueError("Invalid QR code")
    
    if gate_pass.status not in ["active", "overdue"]:
        raise ValueError("Gate pass is not active")
    
    if not gate_pass.exit_time:
        raise ValueError("No exit record found")
    
    if gate_pass.entry_time:
        raise ValueError("Entry already recorded")
    
    gate_pass.status = "completed"
    gate_pass.entry_time = datetime.now(timezone.utc)
    gate_pass.actual_return_date = datetime.now(timezone.utc)
    gate_pass.entry_scanned_by = scanner_id
    
    # Log action
    log = GatePassLog(
        gate_pass_id=gate_pass.id,
        action="entry",
        performed_by=scanner_id,
        notes="Student entered hostel"
    )
    db.session.add(log)
    
    # Audit
    AuditLog.log_action("gate_pass", "entry", gate_pass.id, scanner_id)
    
    db.session.commit()
    return gate_pass


def cancel_gate_pass(gate_pass_id, canceller_id, reason=None):
    """Cancel a gate pass"""
    gate_pass = GatePass.query.get(gate_pass_id)
    if not gate_pass:
        raise ValueError("Gate pass not found")
    
    if gate_pass.status in ["completed", "cancelled"]:
        raise ValueError("Cannot cancel completed or already cancelled gate pass")
    
    gate_pass.status = "cancelled"
    
    # Log action
    log = GatePassLog(
        gate_pass_id=gate_pass.id,
        action="cancelled",
        performed_by=canceller_id,
        notes=reason or "Gate pass cancelled"
    )
    db.session.add(log)
    
    # Audit
    AuditLog.log_action("gate_pass", "cancel", gate_pass.id, canceller_id)
    
    db.session.commit()
    return gate_pass


def mark_overdue_passes():
    """Mark active gate passes as overdue (called by cron/scheduler)"""
    now = datetime.now(timezone.utc)
    overdue_passes = GatePass.query.filter(
        GatePass.status == "active",
        GatePass.expected_return_date < now,
        GatePass.entry_time.is_(None)
    ).all()
    
    count = 0
    for gate_pass in overdue_passes:
        gate_pass.status = "overdue"
        
        # Log action
        log = GatePassLog(
            gate_pass_id=gate_pass.id,
            action="overdue",
            performed_by=None,
            notes="Gate pass marked as overdue (system)"
        )
        db.session.add(log)
        count += 1
    
    if count > 0:
        db.session.commit()
    
    return count


def get_student_gate_pass_stats(student_id):
    """Get gate pass statistics for a student"""
    total = GatePass.query.filter_by(student_id=student_id).count()
    pending = GatePass.query.filter_by(student_id=student_id, status="pending").count()
    active = GatePass.query.filter_by(student_id=student_id, status="active").count()
    overdue = GatePass.query.filter_by(student_id=student_id, status="overdue").count()
    
    return {
        "total": total,
        "pending": pending,
        "active": active,
        "overdue": overdue
    }


def get_pending_gate_passes(hostel_id=None):
    """Get pending gate passes for review"""
    query = GatePass.query.filter_by(status="pending")
    
    if hostel_id:
        # Filter by hostel through student allocation
        from app.models.student import RoomAllocation
        from app.models.hostel import Building
        
        query = query.join(GatePass.student).join(
            RoomAllocation, RoomAllocation.student_id == GatePass.student_id
        ).filter(
            RoomAllocation.status == "active"
        ).join(
            RoomAllocation.bed
        ).join(
            RoomAllocation.bed.room
        ).join(
            RoomAllocation.bed.room.floor
        ).join(
            RoomAllocation.bed.room.floor.building
        ).filter(
            Building.hostel_id == hostel_id
        )
    
    return query.order_by(GatePass.created_at.desc()).all()


def get_active_gate_passes():
    """Get all active gate passes"""
    return GatePass.query.filter(
        GatePass.status.in_(["active", "overdue"])
    ).order_by(GatePass.expected_return_date).all()


def get_overdue_gate_passes():
    """Get overdue gate passes"""
    return GatePass.query.filter_by(status="overdue").order_by(
        GatePass.expected_return_date
    ).all()
