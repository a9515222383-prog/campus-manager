"""Test sports incharge login credentials."""
from app import create_app
from app.models import User
from werkzeug.security import check_password_hash

app = create_app()

with app.app_context():
    user = User.query.filter_by(email="sports@hostel.com").first()
    
    if not user:
        print("❌ User not found!")
    else:
        print(f"✅ User found: {user.email}")
        print(f"Username: {user.username}")
        print(f"Active: {user.is_active}")
        print(f"Verified: {user.is_verified}")
        
        # Test password
        test_password = "sports123"
        is_valid = check_password_hash(user.password_hash, test_password)
        
        print(f"\n🔐 Testing password: {test_password}")
        print(f"Password valid: {is_valid}")
        
        if not is_valid:
            print("\n⚠️  Password doesn't match! Resetting...")
            from werkzeug.security import generate_password_hash
            user.password_hash = generate_password_hash("sports123")
            from app.extensions import db
            db.session.commit()
            print("✅ Password reset to: sports123")
            print("\nTry logging in again!")
