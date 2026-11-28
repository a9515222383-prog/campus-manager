"""
Update demo student parent phone number
Run this to set parent phone for student1 to 9515222383
"""
import os
os.environ.setdefault('FLASK_ENV', 'development')

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.student import StudentProfile

def update_demo_student():
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("UPDATE DEMO STUDENT PARENT PHONE")
        print("=" * 60)
        
        # Find student1
        student_user = User.query.filter_by(email="student1@example.com").first()
        
        if not student_user:
            print("\n❌ Student1 not found!")
            print("Run seed script first: python scripts/seed.py")
            return
        
        profile = student_user.student_profile
        if not profile:
            print("\n❌ Student profile not found!")
            return
        
        # Update parent phone
        old_phone = profile.parent_phone
        profile.parent_phone = "9515222383"
        profile.parent_name = "Mr. Sharma"
        profile.emergency_contact_phone = "9515222383"
        profile.emergency_contact_name = "Mr. Sharma"
        
        db.session.commit()
        
        print(f"\n✅ Updated student1 (Rahul Sharma)")
        print(f"   Email: {student_user.email}")
        print(f"   Roll: {profile.roll_number}")
        print(f"   Old parent phone: {old_phone}")
        print(f"   New parent phone: {profile.parent_phone}")
        print(f"   Parent name: {profile.parent_name}")
        
        print("\n" + "=" * 60)
        print("UPDATE COMPLETE")
        print("=" * 60)
        
        print("\nNow when student1 uses gate pass:")
        print("1. Login as: student1@example.com / Student123!")
        print("2. Create gate pass request")
        print("3. Login as warden and approve")
        print("4. Login as security and scan exit")
        print("5. SMS will be sent to: +919515222383")
        print("\nNote: SMS won't be sent until Twilio credentials configured")
        print("Check logs for: '📱 SMS Preview (not sent)...'")

if __name__ == "__main__":
    update_demo_student()
