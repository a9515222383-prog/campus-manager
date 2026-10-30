from datetime import datetime, timezone
from app.extensions import db


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), index=True)
    action = db.Column(db.String(100), nullable=False)
    resource_type = db.Column(db.String(50))
    resource_id = db.Column(db.Integer)
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))
    extra_data = db.Column(db.Text)  # JSON
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    user = db.relationship("User", foreign_keys=[user_id])

    def __repr__(self):
        return f"<AuditLog {self.action} by user {self.user_id}>"

    @classmethod
    def log_action(cls, resource_type, action, resource_id, user_id, description=None, extra_data=None):
        """
        Create an audit log entry
        
        Args:
            resource_type: Type of resource (e.g., 'gate_pass', 'user', 'room')
            action: Action performed (e.g., 'create', 'update', 'delete', 'review')
            resource_id: ID of the resource
            user_id: ID of user performing the action
            description: Optional description
            extra_data: Optional JSON data
        """
        log = cls(
            user_id=user_id,
            action=f"{resource_type}.{action}",
            resource_type=resource_type,
            resource_id=resource_id,
            description=description,
            extra_data=extra_data
        )
        db.session.add(log)
        return log


class SystemSetting(db.Model):
    __tablename__ = "system_settings"

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text)
    value_type = db.Column(db.String(20), default="string")  # string / int / bool / json
    description = db.Column(db.String(255))
    is_public = db.Column(db.Boolean, default=False, nullable=False)
    updated_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    def __repr__(self):
        return f"<SystemSetting {self.key}>"
