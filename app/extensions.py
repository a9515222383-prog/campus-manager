from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from flask_mail import Mail
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask import jsonify, request, redirect, url_for

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()
mail = Mail()
limiter = Limiter(key_func=get_remote_address)

# Login manager settings
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"
login_manager.session_protection = "strong"

# Custom unauthorized handler for API requests
@login_manager.unauthorized_handler
def unauthorized():
    """Handle unauthorized access - return JSON for API requests, redirect for regular requests"""
    # Check if this is an API/AJAX request
    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
       request.path.startswith(('/api/', '/gate-pass/scan/', '/mess/api/')):
        return jsonify({"success": False, "message": "Authentication required"}), 401
    # Regular request - redirect to login
    return redirect(url_for('auth.login', next=request.url))
