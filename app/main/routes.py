from flask import redirect, url_for
from flask_login import current_user
from app.main import main_bp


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
    
    # Route to role-specific dashboards
    if role == "admin":
        return redirect(url_for("admin.dashboard"))
    elif role == "warden":
        return redirect(url_for("admin.dashboard"))  # Warden uses admin dashboard
    elif role == "gate_security":
        return redirect(url_for("gate_pass.scan"))  # Gate security goes to scanner
    elif role == "mess_manager":
        return redirect(url_for("mess.index"))
    elif role == "sports_incharge":
        return redirect(url_for("sports.authority_dashboard"))
    elif role == "student":
        return render_template("dashboard/student.html", role=role)
    else:
        # Default dashboard for other roles
        return render_template("dashboard/index.html", role=role)
