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
    from app.student import student_bp
    from app.gate_pass import gate_pass_bp
    from app.sports import sports_bp
    from app.mess import mess_bp
    from app.complaints import complaints_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(gate_pass_bp)
    app.register_blueprint(sports_bp)
    app.register_blueprint(mess_bp)
    app.register_blueprint(complaints_bp)
    
    # Initialize database in background (don't block startup)
    if config_name == 'production':
        import threading
        def init_database():
            with app.app_context():
                try:
                    from sqlalchemy import text
                    # Test connection
                    db.session.execute(text('SELECT 1'))
                    
                    # Check if tables exist
                    inspector = db.inspect(db.engine)
                    tables = inspector.get_table_names()
                    
                    if not tables or 'users' not in tables:
                        print("⚠️  Creating database tables...")
                        db.create_all()
                        
                        # Create initial data
                        from app.models import Role, User
                        from bcrypt import hashpw, gensalt
                        
                        # Create roles
                        roles_data = [
                            {'name': 'admin', 'display_name': 'Administrator', 'description': 'System Administrator'},
                            {'name': 'warden', 'display_name': 'Warden', 'description': 'Hostel Warden'},
                            {'name': 'gate_security', 'display_name': 'Gate Security', 'description': 'Gate Security Personnel'},
                            {'name': 'mess_manager', 'display_name': 'Mess Manager', 'description': 'Mess Manager'},
                            {'name': 'sports_incharge', 'display_name': 'Sports Incharge', 'description': 'Sports Incharge'},
                            {'name': 'student', 'display_name': 'Student', 'description': 'Hostel Student'},
                        ]
                        
                        roles = {}
                        for role_data in roles_data:
                            role = Role(
                                name=role_data['name'],
                                display_name=role_data['display_name'],
                                description=role_data['description'],
                                is_system_role=True
                            )
                            db.session.add(role)
                            roles[role_data['name']] = role
                        
                        db.session.commit()
                        
                        # Create default users
                        users_data = [
                            {'email': 'admin@hostelos.com', 'username': 'admin', 'password': 'admin123', 
                             'first_name': 'System', 'last_name': 'Administrator', 'phone': '1234567890', 'role': 'admin'},
                            {'email': 'warden@hostelos.com', 'username': 'warden', 'password': 'warden123',
                             'first_name': 'Hostel', 'last_name': 'Warden', 'phone': '9876543213', 'role': 'warden'},
                            {'email': 'security@hostelos.com', 'username': 'gate_security', 'password': 'security123',
                             'first_name': 'Gate', 'last_name': 'Security', 'phone': '9876543210', 'role': 'gate_security'},
                            {'email': 'mess@hostelos.com', 'username': 'mess_manager', 'password': 'mess123',
                             'first_name': 'Mess', 'last_name': 'Manager', 'phone': '9876543211', 'role': 'mess_manager'},
                            {'email': 'sports@hostelos.com', 'username': 'sports_incharge', 'password': 'sports123',
                             'first_name': 'Sports', 'last_name': 'Incharge', 'phone': '9876543212', 'role': 'sports_incharge'},
                        ]
                        
                        for user_data in users_data:
                            user = User(
                                email=user_data['email'],
                                username=user_data['username'],
                                password_hash=hashpw(user_data['password'].encode('utf-8'), gensalt()).decode('utf-8'),
                                first_name=user_data['first_name'],
                                last_name=user_data['last_name'],
                                phone=user_data['phone'],
                                is_active=True,
                                is_verified=True
                            )
                            user.roles.append(roles[user_data['role']])
                            db.session.add(user)
                        
                        db.session.commit()
                        print("✅ Database initialized successfully!")
                    else:
                        # Check if roles need display_name
                        from app.models import Role
                        roles = Role.query.filter(Role.display_name == None).all()
                        if roles:
                            role_names = {
                                'admin': 'Administrator',
                                'warden': 'Warden',
                                'gate_security': 'Gate Security',
                                'mess_manager': 'Mess Manager',
                                'sports_incharge': 'Sports Incharge',
                                'student': 'Student',
                            }
                            for role in roles:
                                role.display_name = role_names.get(role.name, role.name.replace('_', ' ').title())
                            db.session.commit()
                            print(f"✅ Fixed {len(roles)} roles")
                        
                        print("✅ Database already initialized")
                except Exception as e:
                    print(f"⚠️  Database init error: {e}")
                    import traceback
                    traceback.print_exc()
        
        # Start database initialization in background
        thread = threading.Thread(target=init_database)
        thread.daemon = True
        thread.start()
    
    return app
