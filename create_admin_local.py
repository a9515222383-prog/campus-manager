"""Create admin user for local testing"""
import os
os.environ['FLASK_ENV'] = 'development'

from app import create_app, db
from app.models.user import User, Role
from werkzeug.security import generate_password_hash

app = create_app('development')

with app.app_context():
    # Check if admin exists
    admin = User.query.filter_by(username='admin').first()
    
    # Get or create admin role
    admin_role = Role.query.filter_by(name='admin').first()
    if not admin_role:
        admin_role = Role(
            name='admin',
            display_name='Administrator',
            description='System Administrator',
            is_system_role=True
        )
        db.session.add(admin_role)
        db.session.commit()
        print("✅ Admin role created!")
    
    if admin:
        print("⚠️  Admin already exists!")
        print(f"Username: {admin.username}")
        print(f"Email: {admin.email}")
        print("\nTrying to reset password to 'admin123'...")
        admin.password_hash = generate_password_hash('admin123')
        
        # Ensure admin has admin role
        if admin_role not in admin.roles:
            admin.roles.append(admin_role)
        
        db.session.commit()
        print("✅ Password reset to: admin123")
    else:
        # Create new admin
        admin = User(
            username='admin',
            email='admin@hostelos.com',
            password_hash=generate_password_hash('admin123'),
            first_name='System',
            last_name='Administrator',
            is_active=True,
            is_verified=True
        )
        admin.roles.append(admin_role)
        db.session.add(admin)
        db.session.commit()
        print("✅ Admin user created!")
    
    print("\n" + "="*60)
    print("LOGIN CREDENTIALS")
    print("="*60)
    print("Username: admin")
    print("Email: admin@hostelos.com")
    print("Password: admin123")
    print("="*60)
