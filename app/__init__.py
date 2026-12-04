import os
from flask import Flask
from config import config
from app.extensions import db, migrate, login_manager, csrf, mail, limiter


def create_app(config_name: str = None) -> Flask:
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "default")

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])

    # Ensure instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config.get("UPLOAD_FOLDER", "instance/uploads"), exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    
    # Initialize mail with error handling
    try:
        mail.init_app(app)
        if app.config.get('MAIL_USERNAME') and app.config.get('MAIL_PASSWORD'):
            app.logger.info("Mail configuration loaded successfully")
        else:
            app.logger.warning("Mail credentials not configured - email features disabled")
    except Exception as e:
        app.logger.error(f"Failed to initialize mail: {e}")
    
    limiter.init_app(app)

    # Import all models so Alembic can detect them
    with app.app_context():
        from app.models import (  # noqa: F401
            User, Role, Permission, UserRole, RolePermission,
            Institution, Hostel, Building, Floor, Room, Bed,
            AuditLog, SystemSetting,
            StudentProfile, RoomAllocation, RoomTransferRequest,
            GatePass, GatePassLog,
            FeeStructure, Invoice, InvoiceLineItem, Payment,
            MessMenu, MessAttendance, MessBill, MessInventory,
            Complaint, ComplaintComment,
            SportsFacility, SportsBooking,
            Attendance, Announcement,
        )

    # Register blueprints
    from app.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")

    from app.admin import admin_bp
    app.register_blueprint(admin_bp, url_prefix="/admin")

    from app.students import students_bp
    app.register_blueprint(students_bp, url_prefix="/students")

    from app.gate_pass import gate_pass_bp
    app.register_blueprint(gate_pass_bp, url_prefix="/gate-pass")

    from app.finance import finance_bp
    app.register_blueprint(finance_bp, url_prefix="/finance")

    from app.mess import mess_bp
    app.register_blueprint(mess_bp, url_prefix="/mess")

    from app.complaints import complaints_bp
    app.register_blueprint(complaints_bp, url_prefix="/complaints")

    from app.sports import sports_bp
    app.register_blueprint(sports_bp, url_prefix="/sports")

    from app.main import main_bp
    app.register_blueprint(main_bp)

    # Register error handlers
    _register_error_handlers(app)

    return app


def _register_error_handlers(app: Flask):
    from flask import render_template

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(429)
    def too_many_requests(e):
        return render_template("errors/429.html"), 429

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return render_template("errors/500.html"), 500
