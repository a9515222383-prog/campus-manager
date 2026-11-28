from app.extensions import db
from app.models.gate_pass import GatePass, GatePassLog
from app.models.audit import AuditLog
from app.services.sms_service import sms_service
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)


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
    
    # Send SMS notification to parent
    try:
        if gate_pass.student and gate_pass.student.parent_phone:
            exit_time_str = gate_pass.exit_time.strftime("%d-%b-%Y %I:%M %p")
            sms_service.send_gate_pass_exit_notification(
                student_name=gate_pass.student.user.full_name,
                parent_phone=gate_pass.student.parent_phone,
                destination=gate_pass.destination,
                exit_time=exit_time_str
            )
            logger.info(f"Exit SMS sent for gate pass {gate_pass.id}")
    except Exception as e:
        # Log error but don't fail the exit process
        logger.error(f"Failed to send exit SMS for gate pass {gate_pass.id}: {e}")
    
    return gate_pass


def scan_entry(qr_code, scanner_id):
    """Record student entry via QR scan or OTP code"""
    gate_pass = None
    
    # Check if it's a 6-digit OTP or full QR code
    if len(qr_code) == 6 and qr_code.isdigit():
        # Try entry OTP first (secure method)
        gate_pass = GatePass.query.filter_by(entry_otp_code=qr_code).first()
        
        # Backward compatibility: fallback to exit OTP if entry OTP is NULL
        if not gate_pass:
            gate_pass_fallback = GatePass.query.filter_by(otp_code=qr_code).first()
            if gate_pass_fallback:
                # Check if entry OTP exists - if it does, deny access with exit OTP
                if gate_pass_fallback.entry_otp_code is not None:
                    logger.warning(f"Attempted entry with exit OTP for gate pass {gate_pass_fallback.id}")
                    raise ValueError("Invalid entry code. Please use your entry OTP.")
                else:
                    # Old gate pass without entry OTP - allow for backward compatibility
                    logger.warning(f"Backward compatibility: Gate pass {gate_pass_fallback.id} entered using exit OTP")
                    gate_pass = gate_pass_fallback
            else:
                # No gate pass found with this OTP at all
                raise ValueError("Invalid OTP code. Please check the code and try again.")
    else:
        # QR code entry
        gate_pass = GatePass.query.filter_by(qr_code=qr_code).first()
    
    if not gate_pass:
        raise ValueError("Invalid QR code or OTP")
    
    if gate_pass.status not in ["active", "overdue"]:
        raise ValueError(f"Gate pass is {gate_pass.status}, not active. Student must exit first.")
    
    if not gate_pass.exit_time:
        raise ValueError("Student has not exited yet")
    
    if gate_pass.entry_time:
        raise ValueError("Entry already recorded for this gate pass")
    
    # Check if late return
    was_overdue = gate_pass.status == "overdue"
    
    gate_pass.status = "completed"
    gate_pass.entry_time = datetime.now(timezone.utc)
    gate_pass.actual_return_date = datetime.now(timezone.utc)
    gate_pass.entry_scanned_by = scanner_id
    
    # Invalidate entry OTP (one-time use)
    gate_pass.entry_otp_code = None
    
    # Log action
    log = GatePassLog(
        gate_pass_id=gate_pass.id,
        action="entry",
        performed_by=scanner_id,
        notes="Student entered hostel" + (" (late return)" if was_overdue else "")
    )
    db.session.add(log)
    
    # Audit
    AuditLog.log_action("gate_pass", "entry", gate_pass.id, scanner_id)
    
    db.session.commit()
    
    # Send SMS notification to parent
    try:
        if gate_pass.student and gate_pass.student.parent_phone:
            entry_time_str = gate_pass.entry_time.strftime("%d-%b-%Y %I:%M %p")
            status = "late" if was_overdue else "on-time"
            sms_service.send_gate_pass_entry_notification(
                student_name=gate_pass.student.user.full_name,
                parent_phone=gate_pass.student.parent_phone,
                entry_time=entry_time_str,
                status=status
            )
            logger.info(f"Entry SMS sent for gate pass {gate_pass.id}")
    except Exception as e:
        # Log error but don't fail the entry process
        logger.error(f"Failed to send entry SMS for gate pass {gate_pass.id}: {e}")
    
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


def generate_entry_otp(gate_pass_id, student_id):
    """Generate entry OTP for a gate pass when student clicks 'I'm at Gate'"""
    gate_pass = GatePass.query.get(gate_pass_id)
    
    if not gate_pass:
        raise ValueError("Gate pass not found")
    
    # Security: Verify the gate pass belongs to the student
    if gate_pass.student_id != student_id:
        logger.warning(f"Unauthorized entry OTP generation attempt by student {student_id} for gate pass {gate_pass_id}")
        raise ValueError("Unauthorized access")
    
    # Only allow for active passes (student has exited)
    if gate_pass.status not in ["active", "overdue"]:
        raise ValueError("Entry OTP can only be generated for active gate passes")
    
    # Check if already generated
    if gate_pass.entry_otp_code is not None:
        raise ValueError("Entry OTP already generated")
    
    try:
        # Generate the entry OTP
        gate_pass.generate_entry_otp_code()
        
        # Log the generation event
        log = GatePassLog(
            gate_pass_id=gate_pass.id,
            action="entry",
            performed_by=None,
            notes="Entry OTP generated by student"
        )
        db.session.add(log)
        
        # Audit
        AuditLog.log_action("gate_pass", "generate_entry_otp", gate_pass.id, student_id)
        
        db.session.commit()
        
        # Send OTP to student's phone
        try:
            if gate_pass.student and gate_pass.student.parent_phone:
                sms_service.send_entry_otp(
                    student_name=gate_pass.student.user.full_name,
                    phone=gate_pass.student.parent_phone,
                    entry_otp=gate_pass.entry_otp_code
                )
                logger.info(f"Entry OTP SMS sent for gate pass {gate_pass.id}")
        except Exception as e:
            # Log error but don't fail the generation
            logger.error(f"Failed to send entry OTP SMS for gate pass {gate_pass.id}: {e}")
        
        return gate_pass
        
    except ValueError as e:
        db.session.rollback()
        logger.error(f"Failed to generate entry OTP for gate pass {gate_pass_id}: {e}")
        raise
    except Exception as e:
        db.session.rollback()
        logger.error(f"Unexpected error generating entry OTP for gate pass {gate_pass_id}: {e}")
        raise ValueError("Failed to generate entry OTP. Please try again.")
