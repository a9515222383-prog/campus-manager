from datetime import datetime, timezone
from app.extensions import db
import hashlib
import secrets


class GatePass(db.Model):
    __tablename__ = "gate_passes"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False)
    purpose = db.Column(db.String(50), nullable=False)  # home_visit, medical, academic, personal, emergency
    destination = db.Column(db.String(200), nullable=False)
    departure_date = db.Column(db.DateTime, nullable=False)
    expected_return_date = db.Column(db.DateTime, nullable=False)
    actual_return_date = db.Column(db.DateTime)
    emergency_contact = db.Column(db.String(20))
    remarks = db.Column(db.Text)
    
    # Approval workflow
    status = db.Column(db.String(20), nullable=False, default="pending")
    # pending / approved / rejected / active / completed / cancelled / overdue
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    review_notes = db.Column(db.Text)
    reviewed_at = db.Column(db.DateTime)
    
    # QR Code and OTP
    qr_code = db.Column(db.String(64), unique=True)  # SHA-256 hash
    otp_code = db.Column(db.String(6), unique=True, index=True)  # 6-digit OTP for exit verification
    entry_otp_code = db.Column(db.String(6), unique=True, index=True, nullable=True)  # 6-digit OTP for entry verification
    
    # Entry/Exit tracking
    exit_time = db.Column(db.DateTime)
    exit_scanned_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    entry_time = db.Column(db.DateTime)
    entry_scanned_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    student = db.relationship("StudentProfile", backref="gate_passes")
    reviewer = db.relationship("User", foreign_keys=[reviewed_by])
    exit_scanner = db.relationship("User", foreign_keys=[exit_scanned_by])
    entry_scanner = db.relationship("User", foreign_keys=[entry_scanned_by])

    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending','approved','rejected','active','completed','cancelled','overdue')",
            name="ck_gate_pass_status"
        ),
        db.CheckConstraint(
            "purpose IN ('home_visit','medical','academic','personal','emergency')",
            name="ck_gate_pass_purpose"
        ),
    )

    def generate_qr_code(self):
        """Generate unique QR code hash for this gate pass"""
        if not self.qr_code:
            # Generate unique token
            token = f"{self.id}-{self.student_id}-{secrets.token_hex(16)}-{datetime.now(timezone.utc).isoformat()}"
            self.qr_code = hashlib.sha256(token.encode()).hexdigest()
        return self.qr_code
    
    def generate_otp_code(self):
        """Generate unique 6-digit OTP code for exit verification"""
        if not self.otp_code:
            # Generate random 6-digit number
            import random
            while True:
                otp = ''.join([str(random.randint(0, 9)) for _ in range(6)])
                # Check if OTP already exists (very unlikely but be safe)
                existing = GatePass.query.filter_by(otp_code=otp).first()
                if not existing:
                    self.otp_code = otp
                    break
        return self.otp_code
    
    def generate_entry_otp_code(self):
        """Generate unique 6-digit entry OTP code for entry verification"""
        import random
        max_attempts = 10
        
        for attempt in range(max_attempts):
            # Generate random 6-digit number
            otp = ''.join([str(random.randint(0, 9)) for _ in range(6)])
            
            # Ensure different from exit OTP
            if otp == self.otp_code:
                continue
            
            # Check if OTP already exists
            existing = GatePass.query.filter_by(entry_otp_code=otp).first()
            if not existing:
                self.entry_otp_code = otp
                return self.entry_otp_code
        
        raise ValueError(f"Failed to generate unique entry OTP after {max_attempts} attempts")

    @property
    def is_overdue(self):
        """Check if gate pass is overdue"""
        if self.status == "active" and not self.actual_return_date:
            return datetime.now(timezone.utc) > self.expected_return_date.replace(tzinfo=timezone.utc)
        return False

    @property
    def duration_hours(self):
        """Calculate expected duration in hours"""
        if self.departure_date and self.expected_return_date:
            delta = self.expected_return_date - self.departure_date
            return delta.total_seconds() / 3600
        return 0

    def __repr__(self):
        return f"<GatePass {self.id} student={self.student_id}>"


class GatePassLog(db.Model):
    __tablename__ = "gate_pass_logs"

    id = db.Column(db.Integer, primary_key=True)
    gate_pass_id = db.Column(db.Integer, db.ForeignKey("gate_passes.id", ondelete="CASCADE"), nullable=False)
    action = db.Column(db.String(20), nullable=False)  # created, approved, rejected, exit, entry, cancelled
    performed_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    notes = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    gate_pass = db.relationship("GatePass", backref="logs")
    performer = db.relationship("User")

    __table_args__ = (
        db.CheckConstraint(
            "action IN ('created','approved','rejected','exit','entry','cancelled','overdue')",
            name="ck_gate_pass_log_action"
        ),
    )

    def __repr__(self):
        return f"<GatePassLog {self.action} for pass={self.gate_pass_id}>"
