"""Proper test for Gate Security Scanner with authentication"""
from app import create_app, db
from app.models.user import User
from app.models.gate_pass import GatePass
from app.models.student import StudentProfile
import json

def test_scan_with_auth():
    """Test scan endpoints with proper authentication"""
    app = create_app('development')
    
    with app.test_request_context():
        with app.test_client() as client:
            # Get CSRF token from login page
            login_page = client.get('/auth/login')
            
            # Login as security1
            login_response = client.post('/auth/login', data={
                'username': 'security1',
                'password': 'password',
            }, follow_redirects=False)
            
            print(f"Login Status: {login_response.status_code}")
            if login_response.status_code == 302:
                print(f"Redirecting to: {login_response.location}")
            
            # Try to access scan page
            scan_page = client.get('/gate-pass/scan', follow_redirects=True)
            print(f"\nScan Page Status: {scan_page.status_code}")
            
            if scan_page.status_code == 200:
                print("✅ Can access scan page!")
                
                # Test scan_exit with invalid OTP
                print("\n📡 Testing /gate-pass/scan/exit endpoint:")
                response = client.post('/gate-pass/scan/exit', 
                                     data={'qr_code': '999999'},
                                     follow_redirects=False)
                
                print(f"Status Code: {response.status_code}")
                print(f"Content-Type: {response.content_type}")
                
                if 'application/json' in response.content_type:
                    print("✅ Response is JSON!")
                    json_data = response.get_json()
                    print(f"JSON Response: {json.dumps(json_data, indent=2)}")
                else:
                    print("❌ Response is NOT JSON")
                    print(f"Response snippet: {response.get_data(as_text=True)[:300]}")
            else:
                print(f"❌ Cannot access scan page. Status: {scan_page.status_code}")
                print(f"Response: {scan_page.get_data(as_text=True)[:300]}")

if __name__ == '__main__':
    test_scan_with_auth()
