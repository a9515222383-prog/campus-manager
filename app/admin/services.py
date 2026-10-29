from app.extensions import db
from app.models.user import User, Role
from app.models.hostel import Hostel, Building, Floor, Room, Bed
from app.models.audit import AuditLog
from flask import request
from datetime import datetime, timezone


def audit_log(user_id, action, resource_type, resource_id, description):
    """Create audit log entry."""
    log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        description=description,
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string[:255] if request.user_agent else None,
    )
    db.session.add(log)


def create_user(form_data, role_ids, created_by_id):
    """Create new user with roles."""
    user = User(
        email=form_data["email"].lower().strip(),
        username=form_data["username"].lower().strip(),
        first_name=form_data["first_name"].strip(),
        last_name=form_data["last_name"].strip(),
        phone=form_data.get("phone", "").strip() or None,
        is_active=form_data.get("is_active", True),
        is_verified=False,
    )
    user.set_password(form_data["password"])
    
    # Assign roles
    roles = Role.query.filter(Role.id.in_(role_ids)).all()
    user.roles = roles
    
    db.session.add(user)
    db.session.flush()
    
    audit_log(created_by_id, "user_created", "User", user.id, f"Created user {user.username}")
    db.session.commit()
    return user


def update_user(user, form_data, role_ids, updated_by_id):
    """Update existing user."""
    user.email = form_data["email"].lower().strip()
    user.username = form_data["username"].lower().strip()
    user.first_name = form_data["first_name"].strip()
    user.last_name = form_data["last_name"].strip()
    user.phone = form_data.get("phone", "").strip() or None
    user.is_active = form_data.get("is_active", False)
    user.is_verified = form_data.get("is_verified", False)
    user.updated_at = datetime.now(timezone.utc)
    
    # Update roles
    roles = Role.query.filter(Role.id.in_(role_ids)).all()
    user.roles = roles
    
    audit_log(updated_by_id, "user_updated", "User", user.id, f"Updated user {user.username}")
    db.session.commit()
    return user


def toggle_user_status(user, activated_by_id):
    """Activate or deactivate user."""
    user.is_active = not user.is_active
    action = "activated" if user.is_active else "deactivated"
    audit_log(activated_by_id, f"user_{action}", "User", user.id, f"User {user.username} {action}")
    db.session.commit()
    return user


def create_hostel(institution_id, form_data, created_by_id):
    """Create new hostel."""
    hostel = Hostel(
        institution_id=institution_id,
        name=form_data["name"].strip(),
        code=form_data["code"].upper().strip(),
        gender=form_data["gender"],
        address=form_data.get("address", "").strip() or None,
        phone=form_data.get("phone", "").strip() or None,
        total_capacity=form_data["total_capacity"],
        is_active=form_data.get("is_active", True),
    )
    db.session.add(hostel)
    db.session.flush()
    
    audit_log(created_by_id, "hostel_created", "Hostel", hostel.id, f"Created hostel {hostel.code}")
    db.session.commit()
    return hostel


def create_building(hostel_id, form_data, created_by_id):
    """Create building with floors."""
    building = Building(
        hostel_id=hostel_id,
        name=form_data["name"].strip(),
        code=form_data["code"].upper().strip(),
        total_floors=form_data["total_floors"],
        is_active=form_data.get("is_active", True),
    )
    db.session.add(building)
    db.session.flush()
    
    # Create floors automatically
    for floor_num in range(1, form_data["total_floors"] + 1):
        floor = Floor(building_id=building.id, floor_number=floor_num, name=f"Floor {floor_num}")
        db.session.add(floor)
    
    audit_log(created_by_id, "building_created", "Building", building.id, f"Created building {building.code}")
    db.session.commit()
    return building


def create_room(floor_id, form_data, created_by_id):
    """Create room with beds."""
    room = Room(
        floor_id=floor_id,
        room_number=form_data["room_number"].strip(),
        room_type=form_data["room_type"],
        capacity=form_data["capacity"],
        monthly_rent_paise=form_data["monthly_rent"] * 100,  # Convert rupees to paise
        amenities=form_data.get("amenities", "").strip() or None,
        is_active=form_data.get("is_active", True),
        status="available",
    )
    db.session.add(room)
    db.session.flush()
    
    # Create beds automatically
    for bed_num in range(1, form_data["capacity"] + 1):
        bed = Bed(room_id=room.id, bed_number=str(bed_num), status="available")
        db.session.add(bed)
    
    audit_log(created_by_id, "room_created", "Room", room.id, f"Created room {room.room_number}")
    db.session.commit()
    return room


def get_hostel_stats(hostel_id=None):
    """Get hostel statistics."""
    query = Hostel.query
    if hostel_id:
        query = query.filter_by(id=hostel_id)
    
    stats = {
        "total_hostels": query.count(),
        "active_hostels": query.filter_by(is_active=True).count(),
        "total_buildings": Building.query.count(),
        "total_rooms": Room.query.count(),
        "total_beds": Bed.query.count(),
        "available_beds": Bed.query.filter_by(status="available").count(),
        "occupied_beds": Bed.query.filter_by(status="occupied").count(),
    }
    return stats
