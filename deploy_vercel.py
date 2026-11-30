"""
Vercel Deployment Helper - Initialize Database and Create Admin
Run this ONCE after Vercel deployment succeeds
"""
import os

# Set your database URL
os.environ['DATABASE_URL'] = 'postgresql://postgres:Avinash%401223@db.thjfawcjwxzqkivscwzm.supabase.co:5432/postgres'
os.environ['FLASK_ENV'] = 'production'
os.environ['SECRET_KEY'] = 'd9a5705d257a0a662bac80790031b4b5fc609fe27646f5506df4cb11edce2eb3'

from app import create_app, db
from app.models.user import User
from werkzeug.security import generate_password_hash

def initialize_database():
    """Create all database tables"""
    print("=" * 60)
    print("STEP 1: Creating Database Tables")
    print("=" * 60)
    
    # Import all models first
    from app.models.user import User
    from app.models.student import Student
    from app.models.hostel import Hostel, Room, RoomAllocation
    from app.models.gate_pass import GatePass
    from app.models.complaint import Complaint
    from app.models.mess import MessMenu, MessAttendance
    from app.models.finance import FeeStructure, Invoice, Payment
    from app.models.attendance import Attendance
    from app.models.audit import AuditLog
    
    app = create_app('production')
    with app.app_context():
        try:
            # Create all tables
            db.create_all()
            
            # Verify tables
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            
            print(f"✅ Successfully created {len(tables)} tables:")
            for table in tables:
                print(f"   - {table}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating tables: {e}")
            return False

def create_admin_user():
    """Create admin user"""
    print("\n" + "=" * 60)
    print("STEP 2: Creating Admin User")
    print("=" * 60)
    
    app = create_app('production')
    with app.app_context():
        try:
            # Check if admin exists
            existing_admin = User.query.filter_by(username='admin').first()
            
            if existing_admin:
                print("⚠️  Admin user already exists!")
                print(f"   Username: {existing_admin.username}")
                print(f"   Email: {existing_admin.email}")
                return True
            
            # Create admin
            admin = User(
                username='admin',
                email='admin@hostelos.com',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                full_name='System Administrator',
                is_active=True
            )
            
            db.session.add(admin)
            db.session.commit()
            
            print("✅ Admin user created successfully!")
            print("\n" + "=" * 60)
            print("LOGIN CREDENTIALS")
            print("=" * 60)
            print("Username: admin")
            print("Email: admin@hostelos.com")
            print("Password: admin123")
            print("=" * 60)
            print("\n⚠️  CHANGE PASSWORD IMMEDIATELY AFTER FIRST LOGIN!")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating admin: {e}")
            db.session.rollback()
            return False

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("VERCEL DEPLOYMENT - DATABASE SETUP")
    print("=" * 60)
    print()
    
    # Initialize database
    if initialize_database():
        # Create admin user
        create_admin_user()
        
        print("\n" + "=" * 60)
        print("✅ DEPLOYMENT SETUP COMPLETE!")
        print("=" * 60)
        print("\nYour app is ready at: https://your-app.vercel.app")
        print("Login with: admin / admin123")
        print()
    else:
        print("\n❌ Setup failed. Check errors above.")
