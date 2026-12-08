from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import current_user, login_required
from app.auth import auth_bp
from app.auth.forms import LoginForm, PasswordResetRequestForm, PasswordResetForm, ChangePasswordForm
from app.auth.services import authenticate_user, logout_current_user, generate_reset_token, reset_password_with_token
from app.extensions import limiter


@auth_bp.route("/login", methods=["GET", "POST"])
# Temporarily disable rate limiting for testing
# @limiter.limit("20 per minute")
def login():
    try:
        if current_user.is_authenticated:
            return redirect(url_for("main.dashboard"))
    except:
        # Database not initialized yet, that's ok
        pass

    form = LoginForm()
    if form.validate_on_submit():
        try:
            user, error = authenticate_user(
                email=form.email.data,
                password=form.password.data,
                remember=form.remember_me.data,
            )
            if error:
                flash(error, "danger")
                return render_template("auth/login.html", form=form)

            next_page = request.args.get("next")
            # Validate next is a local path to prevent open redirects
            if next_page and next_page.startswith("/") and not next_page.startswith("//"):
                return redirect(next_page)
            return redirect(url_for("main.dashboard"))
        except Exception as e:
            # Database not initialized - redirect to init-db
            flash(f"Database error: {str(e)}. Please initialize the database first.", "danger")
            return redirect(url_for("main.init_database"))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_current_user(current_user.id)
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
@limiter.limit("5 per hour")
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = PasswordResetRequestForm()
    if form.validate_on_submit():
        token = generate_reset_token(form.email.data)
        if token:
            _send_reset_email(form.email.data, token)
        # Always show same message to prevent email enumeration
        flash("If that email is registered, you will receive a reset link shortly.", "info")
        return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html", form=form)


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = PasswordResetForm()
    if form.validate_on_submit():
        success, message = reset_password_with_token(token, form.password.data)
        if success:
            flash(message, "success")
            return redirect(url_for("auth.login"))
        flash(message, "danger")
        return redirect(url_for("auth.forgot_password"))

    return render_template("auth/reset_password.html", form=form, token=token)


@auth_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash("Current password is incorrect.", "danger")
            return render_template("auth/change_password.html", form=form)
        current_user.set_password(form.new_password.data)
        from app.extensions import db
        db.session.commit()
        from app.auth.services import audit
        audit(current_user.id, "password_changed", "User changed their password")
        db.session.commit()
        flash("Password changed successfully.", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("auth/change_password.html", form=form)


def _send_reset_email(email: str, token: str):
    """Send password reset email - gracefully handle mail configuration errors"""
    try:
        # Check if mail is configured
        if not current_app.config.get('MAIL_USERNAME') or not current_app.config.get('MAIL_PASSWORD'):
            current_app.logger.warning(f"Mail not configured - skipping reset email to {email}")
            return
        
        from flask_mail import Message
        from app.extensions import mail
        reset_url = url_for("auth.reset_password", token=token, _external=True)
        msg = Message(
            subject="HostelOS — Password Reset Request",
            recipients=[email],
            html=render_template("auth/email/reset_password.html", reset_url=reset_url),
        )
        mail.send(msg)
        current_app.logger.info(f"Password reset email sent successfully to {email}")
    except Exception as e:
        current_app.logger.error(f"Failed to send reset email to {email}: {e}")
        # Don't raise - we don't want email errors to break the app
