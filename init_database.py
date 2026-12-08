"""
Database initialization script - runs automatically before app starts
"""
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from app.models import Role, User, Permission
from bcrypt import hashpw, gensalt
from sqlalchemy import text, inspect

def init_database():
    """Initialize database with tables and default data"""
    app = create_app('production')
    
    with app.app_context():
        try:
            # Check if tables exist using inspector
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            
            if 'users' in tables:
                # Check if already initialized
                result = db.session.execute(text("SELECT COUNT(*) FROM users")).scalar()
                print(f"✅ Database already initialized with {result} users")
                return True
            else:
                print("📦 Creating database tables...")
        except Exception as e:
            # Tables don't exist, create them
            print(f"📦 Database not initialized, creating tables... ({e})")
            
        try:
            # Create all tables
            db.create_all()
            db.session.commit()
            print("✅ Tables created successfully")
            
            # Create permissions
            permissions_data = [
                {'name': 'admin.view', 'description': 'View admin dashboard', 'module': 'admin'},
                {'name': 'admin.manage_users', 'description': 'Manage users', 'module': 'admin'},
                {'name': 'admin.manage_hostels', 'description': 'Manage hostels', 'module': 'admin'},
                {'name': 'student.view', 'description': 'View students', 'module': 'students'},
                {'name': 'student.manage', 'description': 'Manage students', 'module': 'students'},
                {'name': 'gate_pass.view', 'description': 'View gate passes', 'module': 'gate_pass'},
                {'name': 'gate_pass.create', 'description': 'Create gate passes', 'module': 'gate_pass'},
                {'name': 'gate_pass.approve', 'description': 'Approve gate passes', 'module': 'gate_pass'},
                {'name': 'gate_pass.scan', 'description': 'Scan gate passes', 'module': 'gate_pass'},
                {'name': 'mess.view', 'description': 'View mess info', 'module': 'mess'},
                {'name': 'mess.manage', 'description': 'Manage mess', 'module': 'mess'},
                {'name': 'sports.view', 'description': 'View sports facilities', 'module': 'sports'},
                {'name': 'sports.manage', 'description': 'Manage sports facilities', 'module': 'sports'},
                {'name': 'complaints.view', 'description': 'View complaints', 'module': 'complaints'},
                {'name': 'complaints.create', 'description': 'Create complaints', 'module': 'complaints'},
                {'name': 'complaints.manage', 'description': 'Manage complaints', 'module': 'complaints'},
            ]
            
            permissions = {}
            for pd in permissions_data:
                perm = Permission(name=pd['name'], description=pd['description'], module=pd['module'])
                db.session.add(perm)
                permissions[pd['name']] = perm
            db.session.commit()
            print(f"✅ Created {len(permissions_data)} permissions")
            
            # Create roles with permissions
            roles_data = [
                {
                    'name': 'admin',
                    'display_name': 'Administrator',
                    'permissions': [
                        'admin.view', 'admin.manage_users', 'admin.manage_hostels',
                        'student.view', 'student.manage',
                        'gate_pass.view', 'gate_pass.create', 'gate_pass.approve',
                        'mess.view', 'mess.manage',
                        'sports.view', 'sports.manage',
                        'complaints.view', 'complaints.create', 'complaints.manage'
                    ]
                },
                {
                    'name': 'warden',
                    'display_name': 'Warden',
                    'permissions': [
                        'admin.view',
                        'student.view', 'student.manage',
                        'gate_pass.view', 'gate_pass.approve',
                        'mess.view',
                        'sports.view',
                        'complaints.view', 'complaints.manage'
                    ]
                },
                {
                    'name': 'gate_security',
                    'display_name': 'Gate Security',
                    'permissions': ['gate_pass.view', 'gate_pass.scan']
                },
                {
                    'name': 'mess_manager',
                    'display_name': 'Mess Manager',
                    'permissions': ['mess.view', 'mess.manage']
                },
                {
                    'name': 'sports_incharge',
                    'display_name': 'Sports Incharge',
                    'permissions': ['sports.view', 'sports.manage']
                },
                {
                    'name': 'student',
                    'display_name': 'Student',
                    'permissions': [
                        'gate_pass.view', 'gate_pass.create',
                        'mess.view',
                        'sports.view',
                        'complaints.view', 'complaints.create'
                    ]
                },
            ]
            
            roles = {}
            for rd in roles_data:
                role = Role(
                    name=rd['name'],
                    display_name=rd['display_name'],
                    description=rd.get('description', ''),
                    is_system_role=True
                )
                for perm_name in rd['permissions']:
                    if perm_name in permissions:
                        role.permissions.append(permissions[perm_name])
                db.session.add(role)
                roles[rd['name']] = role
            db.session.commit()
            print(f"✅ Created {len(roles_data)} roles")
            
            # Create default users
            users_data = [
                {'email': 'admin@hostelos.com', 'username': 'admin', 'password': 'admin123', 
                 'first_name': 'Admin', 'last_name': 'User', 'phone': '1234567890', 'role': 'admin'},
                {'email': 'warden@hostelos.com', 'username': 'warden', 'password': 'warden123',
                 'first_name': 'Warden', 'last_name': 'User', 'phone': '9876543213', 'role': 'warden'},
                {'email': 'security@hostelos.com', 'username': 'security', 'password': 'security123',
                 'first_name': 'Security', 'last_name': 'User', 'phone': '9876543210', 'role': 'gate_security'},
                {'email': 'mess@hostelos.com', 'username': 'mess', 'password': 'mess123',
                 'first_name': 'Mess', 'last_name': 'Manager', 'phone': '9876543211', 'role': 'mess_manager'},
                {'email': 'sports@hostelos.com', 'username': 'sports', 'password': 'sports123',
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
            print(f"✅ Created {len(users_data)} default users")
            print("🎉 Database initialization complete!")
            return True
            
        except Exception as e:
            print(f"❌ Database initialization failed: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == '__main__':
    success = init_database()
    sys.exit(0 if success else 1)
