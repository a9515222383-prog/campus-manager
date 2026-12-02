"""Create Sports Incharge user account."""
from app import create_app
from app.models import User, Role
from app.extensions import db
from werkzeug.security import generate_password_hash

def create_sports_incharge():
    """Create sports incharge user with appropriate permissions."""
    app = create_app()
    
    with app.app_context():
        # Check if sports_incharge role exists
        sports_role = Role.query.filter_by(name="sports_incharge").first()
        if not sports_role:
            sports_role = Role(
                name="sports_incharge",
                display_name="Sports Incharge",
                description="Sports Facility Manager - Manages sports bookings and approvals"
            )
            db.session.add(sports_role)
            print("✅ Created 'sports_incharge' role")
        
        # Check if user already exists
        existing_user = User.query.filter_by(email="sports@hostel.com").first()
        if existing_user:
            print(f"⚠️  User already exists: {existing_user.email}")
            response = input("Do you want to reset the password? (y/n): ")
            if response.lower() == 'y':
                existing_user.password_hash = generate_password_hash("sports123")
                db.session.commit()
                print("✅ Password reset to: sports123")
            return
        
        # Create sports incharge user
        sports_user = User(
            email="sports@hostel.com",
            username="sports_incharge",
            first_name="Sports",
            last_name="Incharge",
            password_hash=generate_password_hash("sports123"),
            is_active=True,
            is_verified=True
        )
        db.session.add(sports_user)
        db.session.flush()  # Get the user ID
        
        # Assign role
        sports_user.roles.append(sports_role)
        
        # Add sports permissions
        from app.models import Permission
        
        sports_permissions = [
            "sports.view",
            "sports.manage",
            "sports.book"
        ]
        
        for perm_name in sports_permissions:
            permission = Permission.query.filter_by(name=perm_name).first()
            if not permission:
                permission = Permission(
                    name=perm_name,
                    description=f"Sports permission: {perm_name}"
                )
                db.session.add(permission)
                db.session.flush()
            
            if permission not in sports_role.permissions:
                sports_role.permissions.append(permission)
        
        db.session.commit()
        
        print("\n" + "="*60)
        print("🎉 Sports Incharge Account Created Successfully!")
        print("="*60)
        print(f"📧 Email: sports@hostel.com")
        print(f"🔑 Password: sports123")
        print(f"👤 Name: Sports Incharge")
        print(f"🔐 Role: sports_incharge")
        print(f"✅ Permissions: {', '.join(sports_permissions)}")
        print("="*60)
        print("\n🔗 Login at: http://127.0.0.1:5000/auth/login")
        print("📊 Dashboard: http://127.0.0.1:5000/sports/authority-dashboard")

if __name__ == "__main__":
    create_sports_incharge()
