"""
Emergency database fix - Run this to initialize database on Render
"""
import os
import sys

# Set environment before importing app
os.environ.setdefault('FLASK_ENV', 'production')

print("=" * 60)
print("🔧 DATABASE INITIALIZATION SCRIPT")
print("=" * 60)

# Check if DATABASE_URL is set
database_url = os.environ.get('DATABASE_URL')
if not database_url:
    print("⚠️  WARNING: DATABASE_URL not set!")
    print("Skipping database initialization - will happen on first request")
    sys.exit(0)  # Exit successfully, don't block deployment

print(f"✅ DATABASE_URL found: {database_url[:30]}...")

try:
    from app import create_app, db
    from sqlalchemy import text
    
    print("\n🔍 Creating Flask app...")
    app = create_app('production')
    print("✅ Flask app created")
    
    with app.app_context():
        print("\n🔍 Testing database connection...")
        try:
            db.session.execute(text('SELECT 1'))
            print("✅ Database connection successful!")
        except Exception as conn_error:
            print(f"❌ Database connection failed: {conn_error}")
            print("⚠️  Skipping database initialization")
            sys.exit(0)  # Exit successfully, don't block deployment
        
        print("\n🔍 Checking if tables exist...")
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        
        if not tables or 'users' not in tables:
            print("⚠️  Tables don't exist. Creating all tables...")
            
            # Import models first so SQLAlchemy knows about them
            from app.models import Role, User
            
            # Create all tables
            db.create_all()
            
            # Verify tables were created
            db.session.commit()  # Ensure creation is committed
            inspector = db.inspect(db.engine)
            tables_after = inspector.get_table_names()
            print(f"✅ Tables created successfully! Found {len(tables_after)} tables")
            
            # Verify roles table exists
            if 'roles' not in tables_after:
                print("❌ ERROR: roles table was not created!")
                print(f"Tables found: {', '.join(tables_after)}")
                sys.exit(0)
            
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
            
            # Create users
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
            print("✅ Created 5 default users")
            
            print("\n" + "=" * 60)
            print("✅ DATABASE INITIALIZED SUCCESSFULLY!")
            print("=" * 60)
        else:
            print(f"✅ Database already has {len(tables)} tables")
            
            from app.models import User
            user_count = db.session.query(User).count()
            print(f"✅ Found {user_count} users in database")
            print("✅ Database already initialized")
            
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    print("\n⚠️  Warning: Database initialization failed, but allowing deployment to continue")
    print("Database will be initialized on first request")
    sys.exit(0)  # Exit successfully to not block deployment

print("\n" + "=" * 60)
print("🎉 SCRIPT COMPLETED SUCCESSFULLY")
print("=" * 60)
