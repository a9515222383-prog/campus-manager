"""
Initialize database with tables and initial data
Run this AFTER the app starts for the first time
"""
import os
os.environ.setdefault('FLASK_ENV', 'production')

from app import create_app, db
from app.models import Role, User, Permission
from app.sports.models import SportsFacility
from sqlalchemy import text

def init_database():
    """Initialize database with tables and essential data"""
    app = create_app('production')
    
    with app.app_context():
        try:
            # Test database connection
            db.session.execute(text('SELECT 1'))
            print("✅ Database connection successful!")
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            raise
        
        print("🗄️  Creating database tables...")
        db.create_all()
        print("✅ Tables created successfully!")
        
        # Check if data already exists
        try:
            if Role.query.first() is not None:
                print("⚠️  Database already initialized. Skipping data creation.")
                return
        except Exception:
            # Table might not exist yet, continue with initialization
            pass
        
        print("👤 Creating roles and permissions...")
        
        # Create Roles
        roles_data = [
            {'name': 'admin', 'description': 'Administrator with full access'},
            {'name': 'warden', 'description': 'Hostel Warden'},
            {'name': 'student', 'description': 'Hostel Student'},
            {'name': 'gate_security', 'description': 'Gate Security Personnel'},
            {'name': 'mess_manager', 'description': 'Mess Manager'},
            {'name': 'sports_incharge', 'description': 'Sports Incharge'},
            {'name': 'maintenance', 'description': 'Maintenance Staff'},
            {'name': 'parent', 'description': 'Parent/Guardian'},
        ]
        
        roles = {}
        for role_data in roles_data:
            role = Role(name=role_data['name'], description=role_data['description'])
            db.session.add(role)
            roles[role_data['name']] = role
        
        db.session.commit()
        print(f"✅ Created {len(roles)} roles")
        
        # Create default admin user
        print("👤 Creating default admin user...")
        from bcrypt import hashpw, gensalt
        
        admin_user = User(
            email='admin@hostelos.com',
            username='admin',
            password_hash=hashpw('admin123'.encode('utf-8'), gensalt()).decode('utf-8'),
            first_name='System',
            last_name='Administrator',
            phone='1234567890',
            is_active=True,
            is_verified=True
        )
        admin_user.roles.append(roles['admin'])
        db.session.add(admin_user)
        
        # Create warden user
        warden_user = User(
            email='warden@hostelos.com',
            username='warden',
            password_hash=hashpw('warden123'.encode('utf-8'), gensalt()).decode('utf-8'),
            first_name='Hostel',
            last_name='Warden',
            phone='9876543213',
            is_active=True,
            is_verified=True
        )
        warden_user.roles.append(roles['warden'])
        db.session.add(warden_user)
        
        # Create gate security user
        gate_user = User(
            email='security@hostelos.com',
            username='gate_security',
            password_hash=hashpw('security123'.encode('utf-8'), gensalt()).decode('utf-8'),
            first_name='Gate',
            last_name='Security',
            phone='9876543210',
            is_active=True,
            is_verified=True
        )
        gate_user.roles.append(roles['gate_security'])
        db.session.add(gate_user)
        
        # Create mess manager user
        mess_user = User(
            email='mess@hostelos.com',
            username='mess_manager',
            password_hash=hashpw('mess123'.encode('utf-8'), gensalt()).decode('utf-8'),
            first_name='Mess',
            last_name='Manager',
            phone='9876543211',
            is_active=True,
            is_verified=True
        )
        mess_user.roles.append(roles['mess_manager'])
        db.session.add(mess_user)
        
        # Create sports incharge user
        sports_user = User(
            email='sports@hostelos.com',
            username='sports_incharge',
            password_hash=hashpw('sports123'.encode('utf-8'), gensalt()).decode('utf-8'),
            first_name='Sports',
            last_name='Incharge',
            phone='9876543212',
            is_active=True,
            is_verified=True
        )
        sports_user.roles.append(roles['sports_incharge'])
        db.session.add(sports_user)
        
        db.session.commit()
        print("✅ Created default users")
        
        # Create Sports Facilities
        print("⚽ Creating sports facilities...")
        facilities = [
            {'name': 'Basketball Court', 'description': 'Outdoor basketball court', 'capacity': 10, 'booking_duration': 60},
            {'name': 'Football Ground', 'description': 'Full-size football field', 'capacity': 22, 'booking_duration': 90},
            {'name': 'Badminton Court', 'description': 'Indoor badminton court', 'capacity': 4, 'booking_duration': 60},
            {'name': 'Cricket Ground', 'description': 'Cricket practice ground', 'capacity': 15, 'booking_duration': 120},
            {'name': 'Table Tennis', 'description': 'Indoor table tennis tables', 'capacity': 4, 'booking_duration': 30},
            {'name': 'Volleyball Court', 'description': 'Sand volleyball court', 'capacity': 12, 'booking_duration': 60},
            {'name': 'Tennis Court', 'description': 'Outdoor tennis court', 'capacity': 4, 'booking_duration': 60},
            {'name': 'Gymnasium', 'description': 'Fitness center with equipment', 'capacity': 20, 'booking_duration': 60},
        ]
        
        for facility_data in facilities:
            facility = SportsFacility(**facility_data, is_available=True)
            db.session.add(facility)
        
        db.session.commit()
        print(f"✅ Created {len(facilities)} sports facilities")
        
        print("\n" + "="*60)
        print("✅ DATABASE INITIALIZATION COMPLETE!")
        print("="*60)
        print("\n📝 Default Login Credentials:")
        print("-" * 60)
        print("Admin:           admin@hostelos.com / admin123")
        print("Warden:          warden@hostelos.com / warden123")
        print("Gate Security:   security@hostelos.com / security123")
        print("Mess Manager:    mess@hostelos.com / mess123")
        print("Sports Incharge: sports@hostelos.com / sports123")
        print("-" * 60)
        print("\n⚠️  IMPORTANT: Change these passwords immediately after first login!")
        print("="*60)

if __name__ == '__main__':
    try:
        init_database()
    except Exception as e:
        print(f"\n❌ Error initializing database: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
