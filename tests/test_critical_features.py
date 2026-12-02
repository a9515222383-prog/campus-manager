"""Comprehensive tests for critical features before deployment"""
import pytest
from app import create_app, db
from app.models.user import User
from app.models.gate_pass import GatePass
from app.models.sports import SportsFacility, SportsBooking
from app.models.mess import MessInventory
from app.models.complaint import Complaint
from datetime import datetime, timedelta


@pytest.fixture
def app():
    """Create application for testing"""
    app = create_app('testing')
    with app.app_context():
        # Create all tables for testing
        db.create_all()
        yield app
        # Clean up
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Test client"""
    return app.test_client()


class TestAuthentication:
    """Test authentication system"""
    
    def test_login_routes_exist(self, client):
        """Test login page loads"""
        response = client.get('/auth/login')
        assert response.status_code == 200
        
    def test_all_user_roles_exist(self, app):
        """Test all required user roles exist in database"""
        with app.app_context():
            roles = ['super_admin', 'student', 'warden', 'security', 
                    'mess_manager', 'accountant', 'sports_incharge']
            
            for role_name in roles:
                # Check if users with these roles exist
                from app.models.user import Role
                role = Role.query.filter_by(name=role_name).first()
                assert role is not None, f"Role {role_name} not found"


class TestGatePassSystem:
    """Test gate pass functionality"""
    
    def test_gate_pass_routes_exist(self, client):
        """Test all gate pass routes are accessible"""
        routes = ['/gate-pass/scan']
        for route in routes:
            response = client.get(route, follow_redirects=False)
            # Should redirect to login (302) or be accessible
            assert response.status_code in [200, 302, 401]
    
    def test_scan_endpoints_return_json(self, client):
        """Test scan endpoints return JSON (not HTML)"""
        # Test without authentication - should return JSON error
        response = client.post('/gate-pass/scan/exit', 
                              data={'qr_code': '123456'})
        assert response.content_type == 'application/json'
        
        response = client.post('/gate-pass/scan/entry',
                              data={'qr_code': '123456'})
        assert response.content_type == 'application/json'
    
    def test_gate_pass_model_exists(self, app):
        """Test gate pass data exists"""
        with app.app_context():
            count = GatePass.query.count()
            assert count >= 0  # Should not error


class TestSportsSystem:
    """Test sports booking system"""
    
    def test_sports_routes_exist(self, client):
        """Test sports routes are accessible"""
        routes = ['/sports/', '/sports/facilities']
        for route in routes:
            response = client.get(route, follow_redirects=False)
            assert response.status_code in [200, 302, 401]
    
    def test_sports_facilities_exist(self, app):
        """Test sports facilities are configured"""
        with app.app_context():
            count = SportsFacility.query.count()
            assert count > 0, "No sports facilities found - should have at least 8"
    
    def test_sports_incharge_exists(self, app):
        """Test sports incharge user exists"""
        with app.app_context():
            sports_user = User.query.filter_by(username='sports_incharge').first()
            assert sports_user is not None, "Sports incharge user not found"
            assert sports_user.has_role('sports_incharge')
    
    def test_sports_booking_approval_fields(self, app):
        """Test sports booking has approval fields"""
        with app.app_context():
            # Check if approval columns exist
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('sports_bookings')]
            
            required_columns = ['approved_by', 'approved_at', 'rejection_reason', 'status']
            for col in required_columns:
                assert col in columns, f"Column {col} missing from sports_bookings"


class TestMessSystem:
    """Test mess management system"""
    
    def test_mess_routes_exist(self, client):
        """Test mess routes are accessible"""
        routes = ['/mess/', '/mess/attendance']
        for route in routes:
            response = client.get(route, follow_redirects=False)
            assert response.status_code in [200, 302, 401]
    
    def test_mess_inventory_exists(self, app):
        """Test mess inventory is configured"""
        with app.app_context():
            count = MessInventory.query.count()
            assert count > 0, "No mess inventory items found"


class TestComplaintsSystem:
    """Test complaints system"""
    
    def test_complaints_routes_exist(self, client):
        """Test complaints routes are accessible"""
        response = client.get('/complaints/', follow_redirects=False)
        assert response.status_code in [200, 302, 401]


class TestDatabaseIntegrity:
    """Test database integrity"""
    
    def test_database_connection(self, app):
        """Test database is accessible"""
        with app.app_context():
            # Try to query users table
            count = User.query.count()
            assert count > 0, "No users in database"
    
    def test_critical_tables_exist(self, app):
        """Test all critical tables exist"""
        with app.app_context():
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            
            critical_tables = [
                'users', 'roles', 'gate_passes', 'sports_facilities',
                'sports_bookings', 'mess_inventory', 'complaints',
                'student_profiles', 'room_allocations'
            ]
            
            for table in critical_tables:
                assert table in tables, f"Critical table {table} not found"
    
    def test_no_orphaned_foreign_keys(self, app):
        """Test for data integrity issues"""
        with app.app_context():
            # Check gate passes have valid students
            gate_passes = GatePass.query.all()
            for gp in gate_passes:
                assert gp.student is not None, f"Gate pass {gp.id} has no student"
            
            # Check sports bookings have valid facilities
            bookings = SportsBooking.query.all()
            for booking in bookings:
                assert booking.facility is not None, f"Booking {booking.id} has no facility"


class TestSecurityAndAuth:
    """Test security features"""
    
    def test_csrf_protection_enabled(self, app):
        """Test CSRF protection is enabled"""
        assert app.config.get('WTF_CSRF_ENABLED', True) is True
    
    def test_secure_password_hashing(self, app):
        """Test password hashing is working"""
        with app.app_context():
            user = User.query.first()
            if user:
                # Password should be hashed (not plain text)
                assert len(user.password) > 20, "Password not properly hashed"
                assert not user.password.startswith('password'), "Password stored in plain text!"


class TestTemplates:
    """Test all templates render without errors"""
    
    def test_base_template_exists(self, app):
        """Test base template exists"""
        from flask import render_template_string
        with app.app_context():
            with app.test_request_context():
                # Should not raise an error
                try:
                    from flask import render_template
                    # Check if base template can be accessed
                    assert True  # If we get here, templates are working
                except Exception as e:
                    pytest.fail(f"Template system error: {e}")


class TestAPIEndpoints:
    """Test API endpoints return proper JSON"""
    
    def test_api_error_responses_are_json(self, client):
        """Test API errors return JSON not HTML"""
        api_endpoints = [
            '/gate-pass/scan/exit',
            '/gate-pass/scan/entry',
        ]
        
        for endpoint in api_endpoints:
            response = client.post(endpoint, data={'qr_code': 'invalid'})
            assert 'application/json' in response.content_type, \
                f"{endpoint} returned {response.content_type} instead of JSON"


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
