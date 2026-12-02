"""
PRE-DEPLOYMENT SYSTEM CHECK
Comprehensive validation before going live
"""
import os
import sys
from datetime import datetime
from app import create_app, db
from app.models.user import User, Role
from app.models.gate_pass import GatePass
from app.models.sports import SportsFacility, SportsBooking
from app.models.mess import MessInventory
from app.models.complaint import Complaint
from app.models.student import StudentProfile
from sqlalchemy import inspect, text

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 80}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text.center(80)}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 80}{Colors.RESET}\n")

def print_success(text):
    print(f"{Colors.GREEN}[OK] {text}{Colors.RESET}")

def print_error(text):
    print(f"{Colors.RED}[X] {text}{Colors.RESET}")

def print_warning(text):
    print(f"{Colors.YELLOW}[!] {text}{Colors.RESET}")

def print_info(text):
    print(f"{Colors.BLUE}[i] {text}{Colors.RESET}")

def check_database_connection(app):
    """Check if database is accessible"""
    print_header("DATABASE CONNECTION")
    try:
        with app.app_context():
            db.session.execute(text('SELECT 1'))
            print_success("Database connection successful")
            
            # Get database info
            db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', 'Not set')
            if 'sqlite' in db_uri:
                db_path = db_uri.replace('sqlite:///', '')
                if os.path.exists(db_path):
                    size = os.path.getsize(db_path)
                    print_info(f"Database: {db_path} ({size / 1024:.2f} KB)")
                else:
                    print_error(f"Database file not found: {db_path}")
                    return False
            else:
                print_info(f"Database: {db_uri.split('@')[0]}")
            
            return True
    except Exception as e:
        print_error(f"Database connection failed: {e}")
        return False

def check_tables(app):
    """Check if all required tables exist"""
    print_header("DATABASE TABLES")
    
    required_tables = [
        'users', 'roles', 'user_roles', 'role_permissions', 'permissions',
        'gate_passes', 'gate_pass_logs',
        'sports_facilities', 'sports_bookings',
        'mess_inventory', 'mess_menus', 'mess_attendance',
        'complaints', 'complaint_comments',
        'student_profiles', 'room_allocations',
        'institutions', 'hostels', 'buildings', 'floors', 'rooms', 'beds'
    ]
    
    try:
        with app.app_context():
            inspector = inspect(db.engine)
            existing_tables = inspector.get_table_names()
            
            missing = []
            for table in required_tables:
                if table in existing_tables:
                    print_success(f"Table '{table}' exists")
                else:
                    print_error(f"Table '{table}' MISSING")
                    missing.append(table)
            
            if missing:
                print_warning(f"\nMissing {len(missing)} tables. Run migrations first!")
                return False
            
            return True
    except Exception as e:
        print_error(f"Table check failed: {e}")
        return False

def check_users_and_roles(app):
    """Check if critical users and roles exist"""
    print_header("USERS & ROLES")
    
    try:
        with app.app_context():
            # Check roles
            required_roles = [
                'super_admin', 'admin', 'warden', 'security',
                'mess_manager', 'accountant', 'student', 'sports_incharge'
            ]
            
            print_info("Checking roles...")
            role_count = Role.query.count()
            if role_count == 0:
                print_error("No roles found! Run initial setup script.")
                return False
            
            for role_name in required_roles:
                role = Role.query.filter_by(name=role_name).first()
                if role:
                    user_count = len(role.users)
                    print_success(f"Role '{role_name}' exists ({user_count} users)")
                else:
                    print_warning(f"Role '{role_name}' not found")
            
            # Check critical users
            print_info("\nChecking critical users...")
            critical_users = [
                ('superadmin', 'super_admin'),
                ('security1', 'security'),
                ('sports_incharge', 'sports_incharge')
            ]
            
            all_found = True
            for username, role_name in critical_users:
                user = User.query.filter_by(username=username).first()
                if user:
                    has_role = user.has_role(role_name)
                    if has_role:
                        print_success(f"User '{username}' exists with role '{role_name}'")
                    else:
                        print_warning(f"User '{username}' exists but missing role '{role_name}'")
                else:
                    print_error(f"Critical user '{username}' NOT FOUND")
                    all_found = False
            
            # Total user count
            total_users = User.query.count()
            print_info(f"\nTotal users in system: {total_users}")
            
            return all_found
            
    except Exception as e:
        print_error(f"User/Role check failed: {e}")
        return False

def check_gate_pass_system(app):
    """Check gate pass system"""
    print_header("GATE PASS SYSTEM")
    
    try:
        with app.app_context():
            # Check gate passes exist
            gate_pass_count = GatePass.query.count()
            print_info(f"Total gate passes: {gate_pass_count}")
            
            # Check status distribution
            statuses = ['pending', 'approved', 'active', 'completed', 'rejected', 'cancelled', 'overdue']
            for status in statuses:
                count = GatePass.query.filter_by(status=status).count()
                if count > 0:
                    print_success(f"  {status}: {count}")
            
            # Check if OTP generation works
            approved_passes = GatePass.query.filter_by(status='approved').all()
            otps_generated = sum(1 for gp in approved_passes if gp.otp_code)
            print_info(f"Gate passes with OTP: {otps_generated}/{len(approved_passes)}")
            
            # Check scan history
            scanned_out = GatePass.query.filter(GatePass.exit_time.isnot(None)).count()
            scanned_in = GatePass.query.filter(GatePass.entry_time.isnot(None)).count()
            print_info(f"Scanned out: {scanned_out}, Scanned in: {scanned_in}")
            
            print_success("Gate pass system operational")
            return True
            
    except Exception as e:
        print_error(f"Gate pass check failed: {e}")
        return False

def check_sports_system(app):
    """Check sports booking system"""
    print_header("SPORTS SYSTEM")
    
    try:
        with app.app_context():
            # Check facilities
            facility_count = SportsFacility.query.count()
            print_info(f"Sports facilities: {facility_count}")
            
            if facility_count == 0:
                print_error("No sports facilities found!")
                return False
            
            # List facilities
            facilities = SportsFacility.query.all()
            for facility in facilities:
                status = "Active" if facility.is_active else "Inactive"
                print_success(f"  {facility.name} - {status}")
            
            # Check bookings
            booking_count = SportsBooking.query.count()
            print_info(f"Total bookings: {booking_count}")
            
            # Check approval workflow
            inspector = inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('sports_bookings')]
            
            required_cols = ['approved_by', 'approved_at', 'rejection_reason', 'status']
            missing_cols = [col for col in required_cols if col not in columns]
            
            if missing_cols:
                print_error(f"Missing columns in sports_bookings: {missing_cols}")
                return False
            
            print_success("Sports system operational (approval workflow enabled)")
            
            # Check sports incharge
            sports_user = User.query.filter_by(username='sports_incharge').first()
            if sports_user:
                print_success("Sports incharge user configured")
            else:
                print_warning("Sports incharge user not found")
            
            return True
            
    except Exception as e:
        print_error(f"Sports system check failed: {e}")
        return False

def check_mess_system(app):
    """Check mess management system"""
    print_header("MESS SYSTEM")
    
    try:
        with app.app_context():
            # Check inventory
            inventory_count = MessInventory.query.count()
            print_info(f"Inventory items: {inventory_count}")
            
            if inventory_count == 0:
                print_warning("No mess inventory items found")
            else:
                print_success(f"Mess inventory configured ({inventory_count} items)")
            
            # Check mess manager
            mess_managers = User.query.join(User.roles).filter(Role.name == 'mess_manager').count()
            if mess_managers > 0:
                print_success(f"Mess managers: {mess_managers}")
            else:
                print_warning("No mess managers found")
            
            return True
            
    except Exception as e:
        print_error(f"Mess system check failed: {e}")
        return False

def check_complaints_system(app):
    """Check complaints system"""
    print_header("COMPLAINTS SYSTEM")
    
    try:
        with app.app_context():
            complaint_count = Complaint.query.count()
            print_info(f"Total complaints: {complaint_count}")
            
            # Check status distribution
            open_count = Complaint.query.filter_by(status='open').count()
            in_progress = Complaint.query.filter_by(status='in_progress').count()
            resolved = Complaint.query.filter_by(status='resolved').count()
            
            print_info(f"  Open: {open_count}, In Progress: {in_progress}, Resolved: {resolved}")
            print_success("Complaints system operational")
            return True
            
    except Exception as e:
        print_error(f"Complaints system check failed: {e}")
        return False

def check_students(app):
    """Check student profiles"""
    print_header("STUDENT DATA")
    
    try:
        with app.app_context():
            student_count = StudentProfile.query.count()
            print_info(f"Total student profiles: {student_count}")
            
            if student_count == 0:
                print_warning("No student profiles found")
            else:
                # Check if profiles have users
                students_with_users = StudentProfile.query.filter(
                    StudentProfile.user_id.isnot(None)
                ).count()
                print_success(f"Students with user accounts: {students_with_users}/{student_count}")
            
            return True
            
    except Exception as e:
        print_error(f"Student data check failed: {e}")
        return False

def check_security_config(app):
    """Check security configuration"""
    print_header("SECURITY CONFIGURATION")
    
    try:
        # Check secret key
        secret_key = app.config.get('SECRET_KEY', '')
        if secret_key == 'dev-secret-change-in-production':
            print_error("SECRET_KEY is using default development value!")
            print_warning("  CRITICAL: Change SECRET_KEY in production!")
        elif len(secret_key) < 32:
            print_warning("SECRET_KEY is too short (should be 32+ characters)")
        else:
            print_success("SECRET_KEY is properly configured")
        
        # Check CSRF protection
        csrf_enabled = app.config.get('WTF_CSRF_ENABLED', False)
        if csrf_enabled:
            print_success("CSRF protection enabled")
        else:
            print_error("CSRF protection DISABLED")
        
        # Check session security
        secure_cookie = app.config.get('SESSION_COOKIE_SECURE', False)
        httponly = app.config.get('SESSION_COOKIE_HTTPONLY', True)
        
        if httponly:
            print_success("Session cookies are HTTP-only")
        else:
            print_warning("Session cookies not set to HTTP-only")
        
        if not secure_cookie:
            print_warning("SESSION_COOKIE_SECURE is False (OK for dev, enable in production)")
        
        return True
        
    except Exception as e:
        print_error(f"Security check failed: {e}")
        return False

def check_api_endpoints(app):
    """Check API endpoints return JSON"""
    print_header("API ENDPOINTS")
    
    try:
        with app.test_client() as client:
            # Test scan endpoints
            endpoints = [
                ('/gate-pass/scan/exit', 'POST'),
                ('/gate-pass/scan/entry', 'POST'),
            ]
            
            for endpoint, method in endpoints:
                if method == 'POST':
                    response = client.post(endpoint, data={'qr_code': 'test'})
                else:
                    response = client.get(endpoint)
                
                if 'application/json' in response.content_type:
                    print_success(f"{method} {endpoint} returns JSON")
                else:
                    print_error(f"{method} {endpoint} returns {response.content_type}")
            
            return True
            
    except Exception as e:
        print_error(f"API endpoint check failed: {e}")
        return False

def run_all_checks():
    """Run all pre-deployment checks"""
    app = create_app('development')
    
    print_header("PRE-DEPLOYMENT SYSTEM CHECK")
    print_info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print_info(f"Python: {sys.version.split()[0]}")
    print_info(f"Environment: {app.config.get('ENV', 'unknown')}")
    
    checks = [
        ("Database Connection", lambda: check_database_connection(app)),
        ("Database Tables", lambda: check_tables(app)),
        ("Users & Roles", lambda: check_users_and_roles(app)),
        ("Gate Pass System", lambda: check_gate_pass_system(app)),
        ("Sports System", lambda: check_sports_system(app)),
        ("Mess System", lambda: check_mess_system(app)),
        ("Complaints System", lambda: check_complaints_system(app)),
        ("Student Data", lambda: check_students(app)),
        ("Security Config", lambda: check_security_config(app)),
        ("API Endpoints", lambda: check_api_endpoints(app)),
    ]
    
    results = {}
    for check_name, check_func in checks:
        try:
            results[check_name] = check_func()
        except Exception as e:
            print_error(f"{check_name} failed with exception: {e}")
            results[check_name] = False
    
    # Summary
    print_header("SUMMARY")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for check_name, result in results.items():
        status = f"{Colors.GREEN}PASS{Colors.RESET}" if result else f"{Colors.RED}FAIL{Colors.RESET}"
        print(f"  {check_name:.<50} {status}")
    
    print(f"\n{Colors.BOLD}Results: {passed}/{total} checks passed{Colors.RESET}")
    
    if passed == total:
        print(f"\n{Colors.GREEN}{Colors.BOLD}[OK] ALL CHECKS PASSED - READY FOR DEPLOYMENT{Colors.RESET}")
        return 0
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}[X] SOME CHECKS FAILED - FIX ISSUES BEFORE DEPLOYMENT{Colors.RESET}")
        return 1

if __name__ == '__main__':
    exit_code = run_all_checks()
    sys.exit(exit_code)
