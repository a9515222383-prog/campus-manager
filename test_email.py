"""
Test email configuration
Run this locally to test if email settings work before deploying
"""
import os
from flask_mail import Mail, Message
from app import create_app

# Set your email credentials here for testing
os.environ['MAIL_SERVER'] = 'smtp.gmail.com'
os.environ['MAIL_PORT'] = '587'
os.environ['MAIL_USE_TLS'] = 'true'
os.environ['MAIL_USERNAME'] = 'your-email@gmail.com'  # CHANGE THIS
os.environ['MAIL_PASSWORD'] = 'your-app-password'      # CHANGE THIS
os.environ['MAIL_DEFAULT_SENDER'] = 'HostelOS <your-email@gmail.com>'  # CHANGE THIS

def test_email():
    """Test sending a simple email"""
    print("🔧 Creating Flask app...")
    app = create_app('development')
    
    with app.app_context():
        from app.extensions import mail
        
        print("📧 Attempting to send test email...")
        
        try:
            msg = Message(
                subject="HostelOS Test Email",
                recipients=[os.environ['MAIL_USERNAME']],  # Send to yourself
                body="If you receive this, email configuration is working! ✅"
            )
            
            mail.send(msg)
            print("✅ SUCCESS! Email sent successfully!")
            print(f"📬 Check inbox: {os.environ['MAIL_USERNAME']}")
            return True
            
        except Exception as e:
            print(f"❌ ERROR: Failed to send email")
            print(f"Error details: {e}")
            print("\n💡 Common fixes:")
            print("- Gmail: Enable 2-Step Verification and use App Password")
            print("- Check MAIL_USERNAME and MAIL_PASSWORD are correct")
            print("- Ensure MAIL_PORT is 587")
            return False

if __name__ == '__main__':
    print("="*60)
    print("📧 EMAIL CONFIGURATION TEST")
    print("="*60)
    print("\n⚠️  Before running:")
    print("1. Edit this file and add your email credentials")
    print("2. Gmail users: Create App Password (not regular password)")
    print("3. Run: python test_email.py")
    print("\n" + "="*60 + "\n")
    
    # Check if credentials are set
    if 'your-email@gmail.com' in os.environ['MAIL_USERNAME']:
        print("❌ ERROR: Please edit test_email.py and add your email credentials first!")
        print("Look for lines marked with '# CHANGE THIS'")
        exit(1)
    
    test_email()
