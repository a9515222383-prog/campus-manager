"""
Application factory module
"""
import os
from flask import Flask

# Import extensions from extensions.py (single source of truth)
from app.extensions import db, migrate, login_manager, mail, csrf, limiter

# Re-export for convenience (so "from app import db" works)
__all__ = ['db', 'migrate', 'login_manager', 'mail', 'csrf', 'limiter', 'create_app']

def create_app(config_name='development'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load config
    from config import config
    app.config.from_object(config[config_name])
    
    # Initialize extensions with app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    mail.init_app(app)
    csrf.init_app(app)
    
    # Configure limiter with app config
    app.config['RATELIMIT_STORAGE_URL'] = app.config.get('RATELIMIT_STORAGE_URL', 'memory://')
    limiter.init_app(app)
    
    # User loader for login_manager (defined here because it needs models)
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))
    
    # Register blueprints
    from app.auth import auth_bp
    from app.main import main_bp
    from app.admin import admin_bp
    from app.students import students_bp
    from app.gate_pass import gate_pass_bp
    from app.sports import sports_bp
    from app.mess import mess_bp
    from app.complaints import complaints_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(gate_pass_bp)
    app.register_blueprint(sports_bp)
    app.register_blueprint(mess_bp)
    app.register_blueprint(complaints_bp)
    
    # DON'T initialize database automatically - use manual script instead
    # This prevents any delays or errors during startup
    
    return app
