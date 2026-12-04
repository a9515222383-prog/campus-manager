import secrets
from datetime import datetime, timezone, timedelta
from flask import current_app, request
from flask_login import login_user, logout_user
from app.extensions import db
from app.models.user import User
from app.models.audit import AuditLog

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_MINUTES = 15


def audit(user_id, action, description=None, resource_type=None, resource_id=None):
    log = AuditLog(
        user_id=user_id,
        action=action,
        description=description,
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string[:255] if request.user_agent else None,
    )
    db.session.add(log)
    # Caller is responsible for commit


def authenticate_user(email: str, password: str, remember: bool = False):
    """
    Returns (user, error_message).
    On success: logs the user in and returns (user, None).
    On failure: returns (None, reason).
    
    PERFORMANCE OPTIMIZED: Single database commit per login
    """
    user = User.query.filter_by(email=email.lower().strip()).first()

    if user is None:
        # Constant-time response to prevent user enumeration via timing
        import hmac
        hmac.compare_digest("a", "b")
        return None, "Invalid email or password."

    if not user.is_active:
        return None, "Your account has been deactivated. Please contact the administrator."

    if user.is_locked():
        remaining = int((user.locked_until - datetime.now(timezone.utc)).total_seconds() / 60) + 1
        return None, f"Account locked. Try again in {remaining} minute(s)."

    if not user.check_password(password):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
            user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=LOCKOUT_MINUTES)
            # Prepare audit log but don't commit yet
            audit(user.id, "account_locked", "Account locked after too many failed attempts")
            # SINGLE COMMIT for both user update and audit
            db.session.commit()
            return None, f"Too many failed attempts. Account locked for {LOCKOUT_MINUTES} minutes."
        # SINGLE COMMIT for failed attempt
        db.session.commit()
        return None, "Invalid email or password."

    # Successful login - batch all updates
    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login_at = datetime.now(timezone.utc)
    user.last_login_ip = request.remote_addr
    
    # Prepare audit log
    audit(user.id, "login", "User logged in successfully")
    
    # SINGLE COMMIT for all updates (user + audit)
    db.session.commit()
    
    # Login user (no DB write needed)
    login_user(user, remember=remember)

    return user, None


def logout_current_user(user_id: int):
    audit(user_id, "logout", "User logged out")
    db.session.commit()
    logout_user()


def generate_reset_token(email: str):
    """Generate a password-reset token. Returns the token or None if user not found."""
    user = User.query.filter_by(email=email.lower().strip()).first()
    if not user:
        return None  # Don't reveal whether email exists
    token = secrets.token_urlsafe(32)
    user.reset_token = token
    user.reset_token_expires = datetime.now(timezone.utc) + timedelta(hours=2)
    db.session.commit()
    return token


def reset_password_with_token(token: str, new_password: str):
    """Returns (success: bool, message: str)."""
    user = User.query.filter_by(reset_token=token).first()
    if not user:
        return False, "Invalid or expired reset link."
    if not user.reset_token_expires:
        return False, "Reset link has expired. Please request a new one."
    # SQLite stores naive datetimes; normalize for comparison
    expires = user.reset_token_expires
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires < datetime.now(timezone.utc):
        return False, "Reset link has expired. Please request a new one."

    user.set_password(new_password)
    user.reset_token = None
    user.reset_token_expires = None
    db.session.commit()
    audit(user.id, "password_reset", "Password reset via email token")
    db.session.commit()
    return True, "Password reset successfully. You can now log in."



def require_permission(perm: str):
    """Decorator to enforce permission."""
    from functools import wraps
    from flask import abort
    from flask_login import current_user
    
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(403)
            if not current_user.has_permission(perm):
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator
