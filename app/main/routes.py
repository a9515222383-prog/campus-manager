from flask import redirect, url_for, jsonify
from flask_login import current_user
from app.main import main_bp


@main_bp.route("/health")
def health_check():
    """Simple health check endpoint that doesn't require database"""
    return jsonify({"status": "healthy"}), 200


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
