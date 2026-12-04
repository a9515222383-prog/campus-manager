"""
Application factory module
"""
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_mail import Mail
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
mail = Mail()
csrf = CSRFProtect()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

def create_app(config_name='development'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load config
    from config import config
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    mail.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)
    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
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
    
    # Initialize database on first request (lazy initialization)
    if config_name == 'production':
        @app.before_request
        def init_db_once():
            """Initialize database on first request only"""
            # Skip health check endpoint
            from flask import request
            if request.path == '/health':
                return None
                
            if not hasattr(app, '_db_initialized'):
                try:
                    from sqlalchemy import text
                    # Quick check - if users table exists, skip
                    db.session.execute(text("SELECT 1 FROM users LIMIT 1"))
                    app._db_initialized = True
                except Exception:
                    # Tables don't exist, create them
                    try:
                        from app.models import Role, User
                        from bcrypt import hashpw, gensalt
                        
                        db.create_all()
                        db.session.commit()
                        
                        # Create roles
                        roles_data = [
                            {'name': 'admin', 'display_name': 'Administrator'},
                            {'name': 'warden', 'display_name': 'Warden'},
                            {'name': 'gate_security', 'display_name': 'Gate Security'},
                            {'name': 'mess_manager', 'display_name': 'Mess Manager'},
                            {'name': 'sports_incharge', 'display_name': 'Sports Incharge'},
                            {'name': 'student', 'display_name': 'Student'},
                        ]
                        
                        roles = {}
                        for rd in roles_data:
                            role = Role(name=rd['name'], display_name=rd['display_name'], is_system_role=True)
                            db.session.add(role)
                            roles[rd['name']] = role
                        db.session.commit()
                        
                        # Create admin user
                        admin = User(
                            email='admin@hostelos.com', username='admin',
                            password_hash=hashpw(b'admin123', gensalt()).decode('utf-8'),
                            first_name='Admin', last_name='User', phone='1234567890',
                            is_active=True, is_verified=True
                        )
                        admin.roles.append(roles['admin'])
                        db.session.add(admin)
                        db.session.commit()
                        
                        app._db_initialized = True
                    except Exception as e:
                        print(f"DB init error: {e}")
                        app._db_initialized = True  # Don't retry every request
    
    return app
