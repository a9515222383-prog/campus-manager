"""Fix sports incharge password with correct bcrypt format."""
from app import create_app
from app.models import User
from app.extensions import db
import bcrypt

app = create_app()

with app.app_context():
    user = User.query.filter_by(email="sports@hostel.com").first()
    
    if not user:
        print("❌ User not found!")
    else:
        print(f"✅ Found user: {user.email}")
        
        # Create bcrypt password hash
        password = "sports123"
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Update user password
        user.password_hash = password_hash
        db.session.commit()
        
        print(f"✅ Password updated with bcrypt format")
        print(f"\n🔐 Login Credentials:")
        print(f"Email: sports@hostel.com")
        print(f"Username: sports_incharge")
        print(f"Password: sports123")
        print(f"\n✨ Try logging in now!")
