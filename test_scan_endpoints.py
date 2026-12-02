"""Test script to verify Gate Security Scanner endpoints return JSON"""
from app import create_app
from app.models.user import User
from flask_login import login_user
from flask import session

def test_scan_endpoints():
    """Test that scan endpoints return JSON responses"""
    app = create_app('development')
    
    with app.app_context():
        with app.test_client() as client:
            # Find security user
            security_user = User.query.filter_by(username='security1').first()
            
            if not security_user:
                print("❌ Security user not found!")
                return
            
            print(f"✅ Found security user: {security_user.username}")
            
            # Login as security
            login_response = client.post('/auth/login', data={
                'username': 'security1',
                'password': 'password',  # Default password
                'csrf_token': ''  # Test without CSRF for now
            }, follow_redirects=True)
            
            print(f"Login status: {login_response.status_code}")
            
            # Test scan_exit endpoint with invalid QR code
            response = client.post('/gate-pass/scan/exit', data={
                'qr_code': '999999'  # Invalid OTP
            })
            
            print(f"\n📡 Testing /gate-pass/scan/exit endpoint:")
            print(f"Status Code: {response.status_code}")
            print(f"Content-Type: {response.content_type}")
            print(f"Response: {response.get_data(as_text=True)[:200]}")
            
            # Check if it's JSON
            if 'application/json' in response.content_type:
                print("✅ Response is JSON!")
                json_data = response.get_json()
                print(f"JSON data: {json_data}")
            else:
                print("❌ Response is NOT JSON - this is the problem!")
                print(f"Full response:\n{response.get_data(as_text=True)[:500]}")

if __name__ == '__main__':
    test_scan_endpoints()
