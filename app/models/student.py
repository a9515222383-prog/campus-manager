from datetime import datetime, timezone
from app.extensions import db


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    department = db.Column(db.String(100))
    year = db.Column(db.Integer)  # 1, 2, 3, 4
    course = db.Column(db.String(100))  # B.Tech, M.Tech, etc.
    date_of_birth = db.Column(db.Date)
    blood_group = db.Column(db.String(10))
    emergency_contact_name = db.Column(db.String(100))
    emergency_contact_phone = db.Column(db.String(20))
    emergency_contact_relation = db.Column(db.String(50))
    parent_name = db.Column(db.String(100))
    parent_phone = db.Column(db.String(20))
    parent_email = db.Column(db.String(120))
    permanent_address = db.Column(db.Text)
    avatar = db.Column(db.String(255))  # Profile picture path
    id_proof_type = db.Column(db.String(50))  # Aadhar, Passport, etc.
    id_proof_number = db.Column(db.String(50))
    id_proof_document = db.Column(db.String(255))  # Document path
    medical_conditions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    user = db.relationship("User", backref=db.backref("student_profile", uselist=False))
    allocations = db.relationship("RoomAllocation", backref="student", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<StudentProfile {self.roll_number}>"


class RoomAllocation(db.Model):
    __tablename__ = "room_allocations"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False)
    bed_id = db.Column(db.Integer, db.ForeignKey("beds.id", ondelete="CASCADE"), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date)
    status = db.Column(db.String(20), nullable=False, default="active")
    # active / completed / cancelled
    allocated_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    allocation_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    bed = db.relationship("Bed", backref="allocations")
    allocator = db.relationship("User", foreign_keys=[allocated_by])

    __table_args__ = (
        db.CheckConstraint("status IN ('active','completed','cancelled')", name="ck_allocation_status"),
        # Prevent duplicate active allocations for same student
        db.Index("idx_student_active", "student_id", "status"),
    )

    @property
    def room(self):
        return self.bed.room if self.bed else None

    @property
    def floor(self):
        return self.bed.room.floor if self.bed and self.bed.room else None

    @property
    def building(self):
        return self.bed.room.floor.building if self.bed and self.bed.room and self.bed.room.floor else None

    @property
    def hostel(self):
        return self.bed.room.floor.building.hostel if self.bed and self.bed.room and self.bed.room.floor and self.bed.room.floor.building else None

    def __repr__(self):
        return f"<RoomAllocation student={self.student_id} bed={self.bed_id}>"


class RoomTransferRequest(db.Model):
    __tablename__ = "room_transfer_requests"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False)
    current_bed_id = db.Column(db.Integer, db.ForeignKey("beds.id", ondelete="SET NULL"))
    requested_bed_id = db.Column(db.Integer, db.ForeignKey("beds.id", ondelete="SET NULL"))
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")
    # pending / approved / rejected / completed
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    review_notes = db.Column(db.Text)
    reviewed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    student = db.relationship("StudentProfile", backref="transfer_requests")
    current_bed = db.relationship("Bed", foreign_keys=[current_bed_id])
    requested_bed = db.relationship("Bed", foreign_keys=[requested_bed_id])
    reviewer = db.relationship("User", foreign_keys=[reviewed_by])

    __table_args__ = (
        db.CheckConstraint("status IN ('pending','approved','rejected','completed')", name="ck_transfer_status"),
    )

    def __repr__(self):
        return f"<RoomTransferRequest {self.id} student={self.student_id}>"
