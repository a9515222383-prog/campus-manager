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
    
    role = current_user.get_primary_role()
    
    # Redirect specific roles to their dashboards
    if role == "sports_incharge":
        return redirect(url_for("sports.authority_dashboard"))
    
    return render_template("dashboard/index.html", role=role)
