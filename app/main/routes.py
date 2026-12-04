from flask import redirect, url_for, jsonify
from flask_login import current_user
from app.main import main_bp


@main_bp.route("/health")
def health_check():
    """Simple health check endpoint that doesn't require database"""
    return jsonify({"status": "healthy"}), 200


@main_bp.route("/init-db")
def init_database():
    """Initialize database - call this once after deployment"""
    try:
        from app import db
        from app.models import Role, User
        from bcrypt import hashpw, gensalt
        from sqlalchemy import text
        
        # Check if already initialized
        try:
            db.session.execute(text("SELECT 1 FROM users LIMIT 1"))
            return jsonify({"status": "already_initialized", "message": "Database already has users"}), 200
        except:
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
            role = Role(name=rd['name'], display_name=rd['display_name'], description=rd.get('description', ''), is_system_role=True)
            db.session.add(role)
            roles[rd['name']] = role
        db.session.commit()
        
        # Create admin user
        admin = User(
            email='admin@hostelos.com',
            username='admin',
            password_hash=hashpw(b'admin123', gensalt()).decode('utf-8'),
            first_name='Admin',
            last_name='User',
            phone='1234567890',
            is_active=True,
            is_verified=True
        )
        admin.roles.append(roles['admin'])
        db.session.add(admin)
        db.session.commit()
        
        return jsonify({
            "status": "success",
            "message": "Database initialized successfully",
            "credentials": "admin@hostelos.com / admin123"
        }), 200
        
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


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
