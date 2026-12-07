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
        from app.models import Role, User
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
        
        # Create roles
        roles_data = [
            {'name': 'admin', 'display_name': 'Administrator'},
            {'name': 'warden', 'display_name': 'Warden'},
            {'name': 'gate_security', 'display_name': 'Gate Security'},
            {'name': 'mess_manager', 'display_name': 'Mess Manager'},
            {'name': 'sports_incharge', 'display_name': 'Sports Incharge'},
            {'name': 'student', 'display_name': 'Student'},
        ]
        
        roles = {}
        for rd in roles_data:
            role = Role(
                name=rd['name'],
                display_name=rd['display_name'],
                description=rd.get('description', ''),
                is_system_role=True
            )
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
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
def dashboard():
    from flask_login import login_required
    from flask import render_template
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login"))
    
    # Get user's primary role
    role = current_user.get_primary_role()
    
    # Route to role-specific dashboards using EXISTING routes
    if role == "admin":
        return redirect(url_for("admin.index"))  # Admin home page
    elif role == "warden":
        return redirect(url_for("admin.index"))  # Warden uses admin home
    elif role == "gate_security":
        return redirect(url_for("gate_pass.scan"))  # Gate security scanner
    elif role == "mess_manager":
        return redirect(url_for("mess.index"))  # Mess home page
    elif role == "sports_incharge":
        return redirect(url_for("sports.index"))  # Sports home page
    elif role == "student":
        return render_template("dashboard/student.html", role=role)
    else:
        # Default dashboard for other roles
        return render_template("dashboard/index.html", role=role)
