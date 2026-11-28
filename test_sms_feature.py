"""
Test SMS notification feature
Run this to verify SMS service is properly integrated
"""
import os

# Load .env file if it exists
from pathlib import Path
env_path = Path('.') / '.env'
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv()

os.environ.setdefault('FLASK_ENV', 'development')

from app import create_app
from app.services.sms_service import sms_service

def test_sms_service():
    """Test SMS service initialization"""
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("SMS NOTIFICATION FEATURE TEST")
        print("=" * 60)
        
        # Check SMS service
        print("\n1. SMS Service Status:")
        print(f"   Provider: {sms_service.provider}")
        print(f"   Enabled: {sms_service.enabled}")
        
        if not sms_service.enabled:
            print("\n   WARNING: SMS is DISABLED (testing mode)")
            print("   Set SMS_ENABLED=true to enable real SMS")
        else:
            print("\n   SUCCESS: SMS is ENABLED")
        
        # Test exit notification (won't send if disabled)
        print("\n2. Testing Exit Notification:")
        result = sms_service.send_gate_pass_exit_notification(
            student_name="John Doe",
            parent_phone="9876543210",
            destination="Home",
            exit_time="30-Oct-2026 02:30 PM"
        )
        
        if sms_service.enabled:
            if result:
                print("   SUCCESS: Exit SMS sent successfully")
            else:
                print("   ERROR: Failed to send exit SMS")
        else:
            print("   INFO: SMS disabled - check logs for message preview")
        
        # Test entry notification
        print("\n3. Testing Entry Notification:")
        result = sms_service.send_gate_pass_entry_notification(
            student_name="John Doe",
            parent_phone="9876543210",
            entry_time="30-Oct-2026 06:45 PM",
            status="on-time"
        )
        
        if sms_service.enabled:
            if result:
                print("   SUCCESS: Entry SMS sent successfully")
            else:
                print("   ERROR: Failed to send entry SMS")
        else:
            print("   INFO: SMS disabled - check logs for message preview")
        
        # Environment check
        print("\n4. Environment Configuration:")
        sms_enabled = os.environ.get('SMS_ENABLED', 'false')
        sms_provider = os.environ.get('SMS_PROVIDER', 'twilio')
        twilio_sid = os.environ.get('TWILIO_ACCOUNT_SID', 'not set')
        twilio_phone = os.environ.get('TWILIO_PHONE_NUMBER', 'not set')
        
        print(f"   SMS_ENABLED: {sms_enabled}")
        print(f"   SMS_PROVIDER: {sms_provider}")
        print(f"   TWILIO_ACCOUNT_SID: {twilio_sid[:10]}... (hidden)" if twilio_sid != 'not set' else f"   TWILIO_ACCOUNT_SID: {twilio_sid}")
        print(f"   TWILIO_PHONE_NUMBER: {twilio_phone}")
        
        print("\n" + "=" * 60)
        print("TEST COMPLETE")
        print("=" * 60)
        
        if not sms_service.enabled:
            print("\nTo enable SMS:")
            print("1. Set SMS_ENABLED=true in .env")
            print("2. Configure Twilio credentials (see SMS_SETUP_GUIDE.md)")
            print("3. Run: pip install twilio")
        else:
            print("\nSUCCESS: SMS is configured and ready!")
        
        print("\nNext steps:")
        print("1. Ensure students have parent phone in profile")
        print("2. Test complete workflow: Create → Approve → Exit → Entry")
        print("3. Parent should receive 2 SMS (exit + entry)")

if __name__ == "__main__":
    test_sms_service()
