from app.extensions import db
from app.models.student import StudentProfile, RoomAllocation, RoomTransferRequest
from app.models.hostel import Bed, Room
from app.models.audit import AuditLog
from datetime import datetime, timezone, date
from sqlalchemy import and_, or_


def create_student_profile(user_id, form_data, files=None):
    """Create a student profile"""
    profile = StudentProfile(
        user_id=user_id,
        roll_number=form_data.get("roll_number"),
        department=form_data.get("department"),
        year=form_data.get("year"),
        course=form_data.get("course"),
        date_of_birth=form_data.get("date_of_birth"),
        blood_group=form_data.get("blood_group"),
        emergency_contact_name=form_data.get("emergency_contact_name"),
        emergency_contact_phone=form_data.get("emergency_contact_phone"),
        emergency_contact_relation=form_data.get("emergency_contact_relation"),
        parent_name=form_data.get("parent_name"),
        parent_phone=form_data.get("parent_phone"),
        parent_email=form_data.get("parent_email"),
        permanent_address=form_data.get("permanent_address"),
        id_proof_type=form_data.get("id_proof_type"),
        id_proof_number=form_data.get("id_proof_number"),
        medical_conditions=form_data.get("medical_conditions"),
    )
    
    # Handle file uploads
    if files:
        if "avatar" in files and files["avatar"]:
            # Save avatar file (simplified - actual implementation would use proper file handling)
            profile.avatar = f"avatars/{user_id}_{files['avatar'].filename}"
        if "id_proof_document" in files and files["id_proof_document"]:
            profile.id_proof_document = f"documents/{user_id}_{files['id_proof_document'].filename}"
    
    db.session.add(profile)
    db.session.commit()
    
    # Audit log
    AuditLog.log_action("student_profile", "create", profile.id, user_id)
    
    return profile


def update_student_profile(profile, form_data, files=None):
    """Update a student profile"""
    profile.department = form_data.get("department")
    profile.year = form_data.get("year")
    profile.course = form_data.get("course")
    profile.date_of_birth = form_data.get("date_of_birth")
    profile.blood_group = form_data.get("blood_group")
    profile.emergency_contact_name = form_data.get("emergency_contact_name")
    profile.emergency_contact_phone = form_data.get("emergency_contact_phone")
    profile.emergency_contact_relation = form_data.get("emergency_contact_relation")
    profile.parent_name = form_data.get("parent_name")
    profile.parent_phone = form_data.get("parent_phone")
    profile.parent_email = form_data.get("parent_email")
    profile.permanent_address = form_data.get("permanent_address")
    profile.id_proof_type = form_data.get("id_proof_type")
    profile.id_proof_number = form_data.get("id_proof_number")
    profile.medical_conditions = form_data.get("medical_conditions")
    
    # Handle file uploads
    if files:
        if "avatar" in files and files["avatar"]:
            profile.avatar = f"avatars/{profile.user_id}_{files['avatar'].filename}"
        if "id_proof_document" in files and files["id_proof_document"]:
            profile.id_proof_document = f"documents/{profile.user_id}_{files['id_proof_document'].filename}"
    
    db.session.commit()
    
    # Audit log
    AuditLog.log_action("student_profile", "update", profile.id, profile.user_id)
    
    return profile


def search_available_rooms(hostel_id=None, room_type=None, min_rent=None, max_rent=None):
    """Search for available rooms"""
    query = Room.query.filter_by(is_active=True)
    
    if hostel_id:
        query = query.join(Room.floor).join(Floor.building).filter(Building.hostel_id == hostel_id)
    
    if room_type:
        query = query.filter_by(room_type=room_type)
    
    if min_rent is not None:
        query = query.filter(Room.monthly_rent_paise >= min_rent * 100)
    
    if max_rent is not None:
        query = query.filter(Room.monthly_rent_paise <= max_rent * 100)
    
    # Get rooms with available beds
    available_rooms = []
    for room in query.all():
        available_beds = Bed.query.filter_by(room_id=room.id, status="available", is_active=True).count()
        if available_beds > 0:
            available_rooms.append({
                "room": room,
                "available_beds": available_beds
            })
    
    return available_rooms


def get_available_beds_for_room(room_id):
    """Get available beds in a room"""
    return Bed.query.filter_by(
        room_id=room_id,
        status="available",
        is_active=True
    ).all()


def allocate_room(student_id, bed_id, start_date, end_date, allocated_by, notes=None):
    """Allocate a room to a student with transaction safety"""
    # Check if student already has active allocation
    existing = RoomAllocation.query.filter_by(
        student_id=student_id,
        status="active"
    ).first()
    
    if existing:
        raise ValueError("Student already has an active room allocation")
    
    # Check if bed is available
    bed = Bed.query.get(bed_id)
    if not bed or bed.status != "available":
        raise ValueError("Bed is not available")
    
    # Create allocation
    allocation = RoomAllocation(
        student_id=student_id,
        bed_id=bed_id,
        start_date=start_date,
        end_date=end_date,
        status="active",
        allocated_by=allocated_by,
        allocation_notes=notes
    )
    
    # Update bed status
    bed.status = "occupied"
    
    # Update room occupancy
    room = bed.room
    room.current_occupancy = RoomAllocation.query.filter_by(
        status="active"
    ).join(Bed).filter(Bed.room_id == room.id).count() + 1
    
    db.session.add(allocation)
    db.session.commit()
    
    # Audit log
    AuditLog.log_action("room_allocation", "create", allocation.id, allocated_by)
    
    return allocation


def deallocate_room(allocation_id, deallocated_by):
    """Deallocate a room"""
    allocation = RoomAllocation.query.get(allocation_id)
    if not allocation:
        raise ValueError("Allocation not found")
    
    allocation.status = "completed"
    allocation.end_date = date.today()
    
    # Update bed status
    bed = allocation.bed
    bed.status = "available"
    
    # Update room occupancy
    room = bed.room
    room.current_occupancy = RoomAllocation.query.filter_by(
        status="active"
    ).join(Bed).filter(Bed.room_id == room.id).count() - 1
    
    db.session.commit()
    
    # Audit log
    AuditLog.log_action("room_allocation", "deallocate", allocation.id, deallocated_by)
    
    return allocation


def create_transfer_request(student_id, current_bed_id, requested_bed_id, reason):
    """Create a room transfer request"""
    # Check if student has pending request
    pending = RoomTransferRequest.query.filter_by(
        student_id=student_id,
        status="pending"
    ).first()
    
    if pending:
        raise ValueError("You already have a pending transfer request")
    
    # Check if requested bed is available
    bed = Bed.query.get(requested_bed_id)
    if not bed or bed.status != "available":
        raise ValueError("Requested bed is not available")
    
    transfer = RoomTransferRequest(
        student_id=student_id,
        current_bed_id=current_bed_id,
        requested_bed_id=requested_bed_id,
        reason=reason,
        status="pending"
    )
    
    db.session.add(transfer)
    db.session.commit()
    
    # Audit log
    AuditLog.log_action("transfer_request", "create", transfer.id, student_id)
    
    return transfer


def review_transfer_request(transfer_id, reviewer_id, status, notes=None):
    """Review a transfer request (approve/reject)"""
    transfer = RoomTransferRequest.query.get(transfer_id)
    if not transfer:
        raise ValueError("Transfer request not found")
    
    transfer.status = status
    transfer.reviewed_by = reviewer_id
    transfer.review_notes = notes
    transfer.reviewed_at = datetime.now(timezone.utc)
    
    # If approved, perform the transfer
    if status == "approved":
        # Find current active allocation
        current_allocation = RoomAllocation.query.filter_by(
            student_id=transfer.student_id,
            status="active"
        ).first()
        
        if current_allocation:
            # Deallocate current room
            deallocate_room(current_allocation.id, reviewer_id)
        
        # Allocate new room
        allocate_room(
            transfer.student_id,
            transfer.requested_bed_id,
            date.today(),
            None,
            reviewer_id,
            f"Transfer from request #{transfer.id}"
        )
        
        transfer.status = "completed"
    
    db.session.commit()
    
    # Audit log
    AuditLog.log_action("transfer_request", "review", transfer.id, reviewer_id)
    
    return transfer


def get_student_dashboard_stats(student_id):
    """Get dashboard statistics for a student"""
    profile = StudentProfile.query.get(student_id)
    if not profile:
        return {}
    
    current_allocation = RoomAllocation.query.filter_by(
        student_id=student_id,
        status="active"
    ).first()
    
    pending_transfers = RoomTransferRequest.query.filter_by(
        student_id=student_id,
        status="pending"
    ).count()
    
    return {
        "has_allocation": current_allocation is not None,
        "current_allocation": current_allocation,
        "pending_transfers": pending_transfers,
        "profile_complete": bool(profile.roll_number and profile.department and profile.date_of_birth)
    }
