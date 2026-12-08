from flask import redirect, url_for, jsonify
from flask_login import current_user
from app.main import main_bp


@main_bp.route("/health")
def health_check():
    """Simple health check endpoint that doesn't require database"""
    import sys
    import app
    import app.extensions
    
    # Debug info to verify correct imports
    db_from_app = getattr(app, 'db', None)
    db_from_extensions = getattr(app.extensions, 'db', None)
    
    return jsonify({
        "status": "healthy",
        "python_version": sys.version,
        "db_from_app": str(db_from_app),
        "db_from_extensions": str(db_from_extensions),
        "same_instance": db_from_app is db_from_extensions if (db_from_app and db_from_extensions) else False
    }), 200


@main_bp.route("/init-db")
def init_database():
    """Initialize database - call this once after deployment"""
    try:
        from app import db
        from app.models import Role, User, Permission
        from bcrypt import hashpw, gensalt
        from sqlalchemy import text
        import os
        
        # Create instance directory if it doesn't exist
        base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
        instance_dir = os.path.join(base_dir, '..', 'instance')
        os.makedirs(instance_dir, exist_ok=True)
        
        # Check if already initialized
        try:
            result = db.session.execute(text("SELECT COUNT(*) FROM users")).scalar()
            if result > 0:
                return jsonify({
                    "status": "already_initialized",
                    "message": f"Database already has {result} users",
                    "users": result
                }), 200
        except:
            # Tables don't exist yet, that's fine
            pass
        
        # Create all tables
        db.create_all()
        db.session.commit()
        
        # Create permissions first
        permissions_data = [
            {'name': 'admin.view', 'description': 'View admin dashboard', 'module': 'admin'},
            {'name': 'admin.manage_users', 'description': 'Manage users', 'module': 'admin'},
            {'name': 'admin.manage_hostels', 'description': 'Manage hostels', 'module': 'admin'},
            {'name': 'student.view', 'description': 'View students', 'module': 'students'},
            {'name': 'student.manage', 'description': 'Manage students', 'module': 'students'},
            {'name': 'gate_pass.view', 'description': 'View gate passes', 'module': 'gate_pass'},
            {'name': 'gate_pass.create', 'description': 'Create gate passes', 'module': 'gate_pass'},
            {'name': 'gate_pass.approve', 'description': 'Approve gate passes', 'module': 'gate_pass'},
            {'name': 'gate_pass.scan', 'description': 'Scan gate passes', 'module': 'gate_pass'},
            {'name': 'mess.view', 'description': 'View mess info', 'module': 'mess'},
            {'name': 'mess.manage', 'description': 'Manage mess', 'module': 'mess'},
            {'name': 'sports.view', 'description': 'View sports facilities', 'module': 'sports'},
            {'name': 'sports.manage', 'description': 'Manage sports facilities', 'module': 'sports'},
            {'name': 'complaints.view', 'description': 'View complaints', 'module': 'complaints'},
            {'name': 'complaints.create', 'description': 'Create complaints', 'module': 'complaints'},
            {'name': 'complaints.manage', 'description': 'Manage complaints', 'module': 'complaints'},
        ]
        
        permissions = {}
        for pd in permissions_data:
            perm = Permission(
                name=pd['name'],
                description=pd['description'],
                module=pd['module']
            )
            db.session.add(perm)
            permissions[pd['name']] = perm
        db.session.commit()
        
        # Create roles with permissions
        roles_data = [
            {
                'name': 'admin',
                'display_name': 'Administrator',
                'permissions': [
                    'admin.view', 'admin.manage_users', 'admin.manage_hostels',
                    'student.view', 'student.manage',
                    'gate_pass.view', 'gate_pass.create', 'gate_pass.approve',
                    'mess.view', 'mess.manage',
                    'sports.view', 'sports.manage',
                    'complaints.view', 'complaints.create', 'complaints.manage'
                ]
            },
            {
                'name': 'warden',
                'display_name': 'Warden',
                'permissions': [
                    'admin.view',
                    'student.view', 'student.manage',
                    'gate_pass.view', 'gate_pass.approve',
                    'mess.view',
                    'sports.view',
                    'complaints.view', 'complaints.manage'
                ]
            },
            {
                'name': 'gate_security',
                'display_name': 'Gate Security',
                'permissions': ['gate_pass.view', 'gate_pass.scan']
            },
            {
                'name': 'mess_manager',
                'display_name': 'Mess Manager',
                'permissions': ['mess.view', 'mess.manage']
            },
            {
                'name': 'sports_incharge',
                'display_name': 'Sports Incharge',
                'permissions': ['sports.view', 'sports.manage']
            },
            {
                'name': 'student',
                'display_name': 'Student',
                'permissions': [
                    'gate_pass.view', 'gate_pass.create',
                    'mess.view',
                    'sports.view',
                    'complaints.view', 'complaints.create'
                ]
            },
        ]
        
        roles = {}
        for rd in roles_data:
            role = Role(
                name=rd['name'],
                display_name=rd['display_name'],
                description=rd.get('description', ''),
                is_system_role=True
            )
            # Assign permissions to role
            for perm_name in rd['permissions']:
                if perm_name in permissions:
                    role.permissions.append(permissions[perm_name])
            db.session.add(role)
            roles[rd['name']] = role
        db.session.commit()
        
        # Create default users
        users_data = [
            {'email': 'admin@hostelos.com', 'username': 'admin', 'password': 'admin123', 
             'first_name': 'Admin', 'last_name': 'User', 'phone': '1234567890', 'role': 'admin'},
            {'email': 'warden@hostelos.com', 'username': 'warden', 'password': 'warden123',
             'first_name': 'Warden', 'last_name': 'User', 'phone': '9876543213', 'role': 'warden'},
            {'email': 'security@hostelos.com', 'username': 'security', 'password': 'security123',
             'first_name': 'Security', 'last_name': 'User', 'phone': '9876543210', 'role': 'gate_security'},
            {'email': 'mess@hostelos.com', 'username': 'mess', 'password': 'mess123',
             'first_name': 'Mess', 'last_name': 'Manager', 'phone': '9876543211', 'role': 'mess_manager'},
            {'email': 'sports@hostelos.com', 'username': 'sports', 'password': 'sports123',
             'first_name': 'Sports', 'last_name': 'Incharge', 'phone': '9876543212', 'role': 'sports_incharge'},
        ]
        
        for user_data in users_data:
            user = User(
                email=user_data['email'],
                username=user_data['username'],
                password_hash=hashpw(user_data['password'].encode('utf-8'), gensalt()).decode('utf-8'),
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                phone=user_data['phone'],
                is_active=True,
                is_verified=True
            )
            user.roles.append(roles[user_data['role']])
            db.session.add(user)
        
        db.session.commit()
        
        return jsonify({
            "status": "success",
            "message": "Database initialized successfully!",
            "roles_created": len(roles_data),
            "users_created": len(users_data),
            "credentials": {
                "admin": "admin@hostelos.com / admin123",
                "warden": "warden@hostelos.com / warden123",
                "security": "security@hostelos.com / security123",
                "mess": "mess@hostelos.com / mess123",
                "sports": "sports@hostelos.com / sports123"
            }
        }), 200
        
    except Exception as e:
        import traceback
        return jsonify({
            "status": "error",
            "message": str(e),
            "traceback": traceback.format_exc()
        }), 500


@main_bp.route("/")
def index():
    try:
        if current_user.is_authenticated:
            return redirect(url_for("main.dashboard"))
    except:
        # Database not initialized yet
        pass
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
def dashboard():
    from flask_login import login_required
    from flask import render_template
    
    try:
        if not current_user.is_authenticated:
            return redirect(url_for("auth.login"))
    except:
        return redirect(url_for("auth.login"))
    
    # Get user's primary role
    try:
        role = current_user.get_primary_role()
    except:
        role = None
    
    # Route to role-specific dashboards - but render default if redirect would fail
    if role == "admin" and current_user.has_permission("admin.view"):
        return redirect(url_for("admin.index"))
    elif role == "warden" and current_user.has_permission("admin.view"):
        return redirect(url_for("admin.index"))
    elif role == "gate_security":
        return redirect(url_for("gate_pass.scan"))
    elif role == "mess_manager":
        return redirect(url_for("mess.index"))
    elif role == "sports_incharge":
        return redirect(url_for("sports.index"))
    elif role == "student":
        return render_template("dashboard/student.html", role=role)
    else:
        # Default dashboard for any role
        return render_template("dashboard/index.html", role=role if role else "user")

        return render_template("dashboard/index.html", role=role)
