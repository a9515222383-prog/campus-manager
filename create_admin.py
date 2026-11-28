"""
Create admin user for Vercel deployment
Run this locally to create admin user in remote database
"""
import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app, db
from app.models.user import User
from werkzeug.security import generate_password_hash

def create_admin():
    """Create admin user"""
    print("🔧 Creating admin user...")
    
    # Create app with production config
    app = create_app('production')
    
    with app.app_context():
        try:
            # Check if admin already exists
            existing_admin = User.query.filter_by(username='admin').first()
            
            if existing_admin:
                print("⚠️  Admin user already exists!")
                print(f"   Username: {existing_admin.username}")
                print(f"   Email: {existing_admin.email}")
                print(f"   Role: {existing_admin.role}")
                return
            
            # Create admin user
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
            print()
            print("=" * 60)
            print("Login Credentials:")
            print("=" * 60)
            print("Username: admin")
            print("Email: admin@hostelos.com")
            print("Password: admin123")
            print("=" * 60)
            print()
            print("⚠️  IMPORTANT: Change this password immediately after first login!")
            
        except Exception as e:
            print(f"❌ Error creating admin user: {e}")
            db.session.rollback()
            raise

if __name__ == "__main__":
    print("=" * 60)
    print("Admin User Creation Script")
    print("=" * 60)
    
    # Check if DATABASE_URL is set
    if not os.environ.get('DATABASE_URL'):
        print("❌ ERROR: DATABASE_URL environment variable not set!")
        print("Please set your database URL in .env file or environment")
        exit(1)
    
    db_url = os.environ.get('DATABASE_URL')
    # Mask password in output
    masked_url = db_url.split('@')[1] if '@' in db_url else 'unknown'
    print(f"📍 Database: ...@{masked_url}")
    print()
    
    create_admin()
    
    print()
    print("=" * 60)
    print("✅ Setup Complete!")
    print("=" * 60)
