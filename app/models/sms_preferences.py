"""
SMS Notification Preferences and Consent Management
For GDPR compliance and cost control
"""
from datetime import datetime, timezone
from app.extensions import db


class SMSPreference(db.Model):
    """Parent SMS notification preferences and consent"""
    __tablename__ = "sms_preferences"
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id", ondelete="CASCADE"), 
                           unique=True, nullable=False)
    
    # Consent tracking (GDPR compliance)
    sms_enabled = db.Column(db.Boolean, default=True, nullable=False)
    consent_given = db.Column(db.Boolean, default=False, nullable=False)
    consent_date = db.Column(db.DateTime)
    consent_ip = db.Column(db.String(45))  # IPv6 support
    
    # Notification preferences
    notify_on_exit = db.Column(db.Boolean, default=True, nullable=False)
    notify_on_entry = db.Column(db.Boolean, default=True, nullable=False)
    notify_on_late_only = db.Column(db.Boolean, default=False, nullable=False)
    
    # Daily digest option (cost optimization)
    daily_digest = db.Column(db.Boolean, default=False, nullable=False)
    digest_time = db.Column(db.Time)  # e.g., 8:00 PM
    
    # Quiet hours (don't send SMS during this time)
    quiet_hours_start = db.Column(db.Time)  # e.g., 11:00 PM
    quiet_hours_end = db.Column(db.Time)    # e.g., 7:00 AM
    
    # Rate limiting per parent
    sms_count_today = db.Column(db.Integer, default=0, nullable=False)
    sms_count_month = db.Column(db.Integer, default=0, nullable=False)
    last_sms_date = db.Column(db.Date)
    last_reset_month = db.Column(db.Integer)  # Month number for reset
    
    # Opt-out tracking
    opted_out = db.Column(db.Boolean, default=False, nullable=False)
    opted_out_date = db.Column(db.DateTime)
    opt_out_reason = db.Column(db.String(500))
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    student = db.relationship("StudentProfile", backref=db.backref("sms_preference", uselist=False))
    
    def can_send_sms(self, is_late=False):
        """Check if SMS can be sent based on preferences"""
        if not self.sms_enabled or self.opted_out or not self.consent_given:
            return False
        
        # Check daily limit (prevent spam)
        if self.sms_count_today >= 10:  # Max 10 SMS per day per parent
            return False
        
        # Check monthly limit (cost control)
        if self.sms_count_month >= 100:  # Max 100 SMS per month per parent
            return False
        
        # If daily digest enabled, don't send individual SMS
        if self.daily_digest:
            return False
        
        # If notify late only, check if it's late
        if self.notify_on_late_only and not is_late:
            return False
        
        # Check quiet hours
        if self.quiet_hours_start and self.quiet_hours_end:
            now_time = datetime.now(timezone.utc).time()
            if self.quiet_hours_start <= now_time or now_time <= self.quiet_hours_end:
                return False
        
        return True
    
    def increment_sms_count(self):
        """Increment SMS counter with date/month reset"""
        from datetime import date
        today = date.today()
        current_month = today.month
        
        # Reset daily counter if new day
        if self.last_sms_date != today:
            self.sms_count_today = 0
            self.last_sms_date = today
        
        # Reset monthly counter if new month
        if self.last_reset_month != current_month:
            self.sms_count_month = 0
            self.last_reset_month = current_month
        
        # Increment counters
        self.sms_count_today += 1
        self.sms_count_month += 1
    
    def __repr__(self):
        return f"<SMSPreference student_id={self.student_id} enabled={self.sms_enabled}>"


class SMSLog(db.Model):
    """SMS delivery log for auditing and troubleshooting"""
    __tablename__ = "sms_logs"
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id", ondelete="SET NULL"))
    gate_pass_id = db.Column(db.Integer, db.ForeignKey("gate_passes.id", ondelete="SET NULL"))
    
    # SMS details
    to_number = db.Column(db.String(20), nullable=False)  # Not storing full number for privacy
    message_type = db.Column(db.String(20), nullable=False)  # exit, entry, late, digest
    message_preview = db.Column(db.String(100))  # First 100 chars for debugging
    
    # Delivery status
    status = db.Column(db.String(20), nullable=False)  # queued, sent, failed, blocked
    provider = db.Column(db.String(20))  # twilio, aws_sns
    provider_message_id = db.Column(db.String(100))  # SID from Twilio
    
    # Error tracking
    error_code = db.Column(db.String(50))
    error_message = db.Column(db.String(500))
    
    # Cost tracking
    cost = db.Column(db.Numeric(10, 4))  # Track SMS cost
    
    # Timestamps
    queued_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    sent_at = db.Column(db.DateTime)
    delivered_at = db.Column(db.DateTime)
    failed_at = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    student = db.relationship("StudentProfile", backref="sms_logs")
    gate_pass = db.relationship("GatePass", backref="sms_logs")
    
    __table_args__ = (
        db.Index("idx_sms_status", "status"),
        db.Index("idx_sms_created", "created_at"),
    )
    
    def __repr__(self):
        return f"<SMSLog {self.id} {self.status}>"
