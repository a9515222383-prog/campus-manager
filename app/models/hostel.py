from datetime import datetime, timezone
from app.extensions import db


class Institution(db.Model):
    __tablename__ = "institutions"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)
    address = db.Column(db.Text)
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    pincode = db.Column(db.String(10))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    logo = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    hostels = db.relationship("Hostel", backref="institution", lazy="dynamic")

    def __repr__(self):
        return f"<Institution {self.code}>"


class Hostel(db.Model):
    __tablename__ = "hostels"

    id = db.Column(db.Integer, primary_key=True)
    institution_id = db.Column(db.Integer, db.ForeignKey("institutions.id", ondelete="RESTRICT"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)
    gender = db.Column(db.String(10), nullable=False)  # male / female / mixed
    warden_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    address = db.Column(db.Text)
    phone = db.Column(db.String(20))
    total_capacity = db.Column(db.Integer, default=0, nullable=False)
    current_occupancy = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    buildings = db.relationship("Building", backref="hostel", lazy="dynamic", cascade="all, delete-orphan")
    warden = db.relationship("User", foreign_keys=[warden_id])

    __table_args__ = (
        db.CheckConstraint("gender IN ('male', 'female', 'mixed')", name="ck_hostel_gender"),
    )

    def __repr__(self):
        return f"<Hostel {self.code}>"


class Building(db.Model):
    __tablename__ = "buildings"

    id = db.Column(db.Integer, primary_key=True)
    hostel_id = db.Column(db.Integer, db.ForeignKey("hostels.id", ondelete="CASCADE"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), nullable=False)
    total_floors = db.Column(db.Integer, default=1, nullable=False)
    total_capacity = db.Column(db.Integer, default=0, nullable=False)
    current_occupancy = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    floors = db.relationship("Floor", backref="building", lazy="dynamic", cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint("hostel_id", "code", name="uq_building_hostel_code"),
    )

    def __repr__(self):
        return f"<Building {self.code}>"


class Floor(db.Model):
    __tablename__ = "floors"

    id = db.Column(db.Integer, primary_key=True)
    building_id = db.Column(db.Integer, db.ForeignKey("buildings.id", ondelete="CASCADE"), nullable=False)
    floor_number = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String(50))
    total_capacity = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    rooms = db.relationship("Room", backref="floor", lazy="dynamic", cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint("building_id", "floor_number", name="uq_floor_building_number"),
    )
    
    @property
    def floor_name(self):
        """Return formatted floor name"""
        if self.name:
            return self.name
        return f"Floor {self.floor_number}" if self.floor_number > 0 else "Ground Floor"

    def __repr__(self):
        return f"<Floor {self.floor_number} in building {self.building_id}>"


class Room(db.Model):
    __tablename__ = "rooms"

    id = db.Column(db.Integer, primary_key=True)
    floor_id = db.Column(db.Integer, db.ForeignKey("floors.id", ondelete="CASCADE"), nullable=False)
    room_number = db.Column(db.String(20), nullable=False)
    room_type = db.Column(db.String(30), nullable=False, default="standard")
    capacity = db.Column(db.Integer, nullable=False, default=1)
    current_occupancy = db.Column(db.Integer, nullable=False, default=0)
    monthly_rent_paise = db.Column(db.Integer, nullable=False, default=0)  # stored in paise
    amenities = db.Column(db.Text)  # JSON list
    status = db.Column(db.String(20), nullable=False, default="available")
    # available / occupied / maintenance / reserved
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    beds = db.relationship("Bed", backref="room", lazy="dynamic", cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint("floor_id", "room_number", name="uq_room_floor_number"),
        db.CheckConstraint("capacity > 0", name="ck_room_capacity_positive"),
        db.CheckConstraint("monthly_rent_paise >= 0", name="ck_room_rent_nonnegative"),
        db.CheckConstraint(
            "status IN ('available','occupied','maintenance','reserved')",
            name="ck_room_status",
        ),
    )

    @property
    def monthly_rent_rupees(self):
        return self.monthly_rent_paise / 100

    def __repr__(self):
        return f"<Room {self.room_number}>"


class Bed(db.Model):
    __tablename__ = "beds"

    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False)
    bed_number = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="available")
    # available / occupied / maintenance / reserved
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("room_id", "bed_number", name="uq_bed_room_number"),
        db.CheckConstraint(
            "status IN ('available','occupied','maintenance','reserved')",
            name="ck_bed_status",
        ),
    )

    def __repr__(self):
        return f"<Bed {self.bed_number} in room {self.room_id}>"
