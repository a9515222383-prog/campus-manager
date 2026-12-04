"""
Emergency database fix - Run this to initialize database on Render
"""
import os
os.environ.setdefault('FLASK_ENV', 'production')

from app import create_app, db
from sqlalchemy import text

def fix_database():
    """Fix database initialization"""
    app = create_app('production')
    
    with app.app_context():
        try:
            print("🔍 Testing database connection...")
            # Test connection
            result = db.session.execute(text('SELECT 1'))
            print("✅ Database connection successful!")
            
            print("\n🔍 Checking if tables exist...")
            # Check if tables exist
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            if not tables or 'users' not in tables:
                print("⚠️  Tables don't exist. Creating all tables...")
                db.create_all()
                print("✅ Tables created successfully!")
                
                # Import models to create initial data
                from app.models import Role, User
                from bcrypt import hashpw, gensalt
                
                print("\n👤 Creating initial roles and users...")
                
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
                print(f"✅ Created {len(roles)} roles")
                
                # Create admin user
                admin = User(
                    email='admin@hostelos.com',
                    username='admin',
                    password_hash=hashpw('admin123'.encode('utf-8'), gensalt()).decode('utf-8'),
                    first_name='System',
                    last_name='Administrator',
                    phone='1234567890',
                    is_active=True,
                    is_verified=True
                )
                admin.roles.append(roles['admin'])
                db.session.add(admin)
                
                # Create warden user
                warden = User(
                    email='warden@hostelos.com',
                    username='warden',
                    password_hash=hashpw('warden123'.encode('utf-8'), gensalt()).decode('utf-8'),
                    first_name='Hostel',
                    last_name='Warden',
                    phone='9876543213',
                    is_active=True,
                    is_verified=True
                )
                warden.roles.append(roles['warden'])
                db.session.add(warden)
                
                # Create gate security
                gate = User(
                    email='security@hostelos.com',
                    username='gate_security',
                    password_hash=hashpw('security123'.encode('utf-8'), gensalt()).decode('utf-8'),
                    first_name='Gate',
                    last_name='Security',
                    phone='9876543210',
                    is_active=True,
                    is_verified=True
                )
                gate.roles.append(roles['gate_security'])
                db.session.add(gate)
                
                # Create mess manager
                mess = User(
                    email='mess@hostelos.com',
                    username='mess_manager',
                    password_hash=hashpw('mess123'.encode('utf-8'), gensalt()).decode('utf-8'),
                    first_name='Mess',
                    last_name='Manager',
                    phone='9876543211',
                    is_active=True,
                    is_verified=True
                )
                mess.roles.append(roles['mess_manager'])
                db.session.add(mess)
                
                # Create sports incharge
                sports = User(
                    email='sports@hostelos.com',
                    username='sports_incharge',
                    password_hash=hashpw('sports123'.encode('utf-8'), gensalt()).decode('utf-8'),
                    first_name='Sports',
                    last_name='Incharge',
                    phone='9876543212',
                    is_active=True,
                    is_verified=True
                )
                sports.roles.append(roles['sports_incharge'])
                db.session.add(sports)
                
                db.session.commit()
                print("✅ Created 5 default users")
                
                print("\n" + "="*60)
                print("✅ DATABASE FIXED SUCCESSFULLY!")
                print("="*60)
                print("\n📝 Login Credentials:")
                print("Admin:   admin@hostelos.com / admin123")
                print("Warden:  warden@hostelos.com / warden123")
                print("Gate:    security@hostelos.com / security123")
                print("Mess:    mess@hostelos.com / mess123")
                print("Sports:  sports@hostelos.com / sports123")
                print("="*60)
            else:
                print(f"✅ Database already has {len(tables)} tables")
                print("Tables:", ', '.join(tables[:10]), '...')
                
                # Check if users exist
                from app.models import User
                user_count = db.session.query(User).count()
                print(f"✅ Found {user_count} users in database")
                
                if user_count == 0:
                    print("⚠️  No users found. Run init_db.py to create users.")
                    
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    return True

if __name__ == '__main__':
    print("="*60)
    print("🔧 DATABASE FIX SCRIPT")
    print("="*60)
    fix_database()
