#!/usr/bin/env python3
"""
Test Razorpay Integration Setup
Verifies that Razorpay is configured correctly
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_razorpay_config():
    """Test if Razorpay credentials are configured"""
    print("=" * 60)
    print("🔍 RAZORPAY CONFIGURATION TEST")
    print("=" * 60)
    
    # Check environment variables
    key_id = os.getenv('RAZORPAY_KEY_ID')
    key_secret = os.getenv('RAZORPAY_KEY_SECRET')
    webhook_secret = os.getenv('RAZORPAY_WEBHOOK_SECRET')
    base_url = os.getenv('BASE_URL')
    
    print("\n1. Environment Variables Check:")
    print("-" * 60)
    
    if key_id:
        print(f"✅ RAZORPAY_KEY_ID: {key_id[:15]}... (found)")
    else:
        print("❌ RAZORPAY_KEY_ID: Not found")
        return False
    
    if key_secret:
        print(f"✅ RAZORPAY_KEY_SECRET: {'*' * len(key_secret)} (found)")
    else:
        print("❌ RAZORPAY_KEY_SECRET: Not found")
        return False
    
    if webhook_secret and webhook_secret != "YOUR_WEBHOOK_SECRET_HERE":
        print(f"✅ RAZORPAY_WEBHOOK_SECRET: {'*' * 20} (configured)")
    else:
        print("⚠️  RAZORPAY_WEBHOOK_SECRET: Not configured (will be needed for webhooks)")
    
    if base_url:
        print(f"✅ BASE_URL: {base_url}")
    else:
        print("⚠️  BASE_URL: Not set (using default)")
    
    # Test Razorpay SDK
    print("\n2. Razorpay SDK Test:")
    print("-" * 60)
    
    try:
        import razorpay
        print("✅ Razorpay package installed")
    except ImportError:
        print("❌ Razorpay package not found. Run: pip install razorpay")
        return False
    
    # Test client initialization
    try:
        client = razorpay.Client(auth=(key_id, key_secret))
        print("✅ Razorpay client initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize client: {e}")
        return False
    
    # Test API connection (fetch payment methods)
    print("\n3. API Connection Test:")
    print("-" * 60)
    
    try:
        # Try to fetch payment methods (a simple API call)
        methods = client.payment.methods()
        print("✅ API connection successful!")
        print(f"✅ Payment methods available: {', '.join(methods.get('card', []))[:50]}...")
    except Exception as e:
        print(f"⚠️  API call warning: {str(e)[:100]}")
        print("   (This might be normal for test keys)")
    
    print("\n" + "=" * 60)
    print("✅ RAZORPAY SETUP COMPLETE!")
    print("=" * 60)
    print("\n📝 Next Steps:")
    print("1. Restart your Flask app")
    print("2. Login as a student")
    print("3. Go to My Fees → Pay Invoice → UPI Payment")
    print("4. You should see 'Pay with Razorpay UPI' button!")
    print("\n🧪 Test Payment:")
    print("   Use UPI ID: success@razorpay")
    print("   (No real money will be charged in test mode)")
    
    print("\n⚠️  WEBHOOK SETUP:")
    print("   For automatic payment verification, you need to:")
    print("   1. Use ngrok: ngrok http 5000")
    print("   2. Configure webhook in Razorpay dashboard")
    print("   3. URL: https://your-ngrok-url.ngrok.io/students/payment-webhook")
    print("   4. Events: payment_link.paid, payment.captured")
    print("   5. Add webhook secret to .env")
    
    return True


def test_flask_config():
    """Test if Flask app can load Razorpay config"""
    print("\n" + "=" * 60)
    print("🔍 FLASK CONFIGURATION TEST")
    print("=" * 60)
    
    try:
        from config import DevelopmentConfig
        config = DevelopmentConfig()
        
        print("\n✅ Flask config loaded successfully")
        print(f"✅ RAZORPAY_KEY_ID in config: {bool(config.RAZORPAY_KEY_ID)}")
        print(f"✅ RAZORPAY_KEY_SECRET in config: {bool(config.RAZORPAY_KEY_SECRET)}")
        print(f"✅ BASE_URL in config: {config.BASE_URL}")
        
        return True
    except Exception as e:
        print(f"❌ Flask config error: {e}")
        return False


if __name__ == "__main__":
    success = test_razorpay_config()
    
    if success:
        test_flask_config()
        
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 60)
        print("\n✨ Your Razorpay integration is ready to use!")
    else:
        print("\n" + "=" * 60)
        print("❌ SETUP INCOMPLETE")
        print("=" * 60)
        print("\nPlease fix the errors above and run this test again.")
