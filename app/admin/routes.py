from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app.admin import admin_bp
from app.admin.forms import UserCreateForm, UserEditForm, HostelForm, BuildingForm, RoomForm
from app.admin import services
from app.models.user import User, Role
from app.models.hostel import Institution, Hostel, Building, Floor, Room
from app.extensions import db


def require_permission(perm: str):
    """Decorator to enforce permission."""
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            if not current_user.has_permission(perm):
                flash("You do not have permission to access this page.", "danger")
                # Return 403 Forbidden instead of redirecting to avoid loops
                from flask import render_template, abort
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator


# ============ Dashboard ============

@admin_bp.route("/")
@require_permission("admin.view")
def index():
    user_count = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    role_count = Role.query.count()
    hostel_stats = services.get_hostel_stats()
    
    return render_template("admin/index.html",
                         user_count=user_count,
                         active_users=active_users,
                         role_count=role_count,
                         hostel_stats=hostel_stats)


# ============ User Management ============

@admin_bp.route("/users")
@require_permission("admin.manage_users")
def users():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()
    role_filter = request.args.get("role", "", type=str)
    status = request.args.get("status", "all")
    
    query = User.query
    
    if search:
        query = query.filter(
            db.or_(
                User.email.ilike(f"%{search}%"),
                User.username.ilike(f"%{search}%"),
                User.first_name.ilike(f"%{search}%"),
                User.last_name.ilike(f"%{search}%")
            )
        )
    
    if status == "active":
        query = query.filter_by(is_active=True)
    elif status == "inactive":
        query = query.filter_by(is_active=False)
    
    if role_filter:
        query = query.join(User.roles).filter(Role.name == role_filter)
    
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    roles = Role.query.all()
    
    return render_template("admin/users/list.html",
                         users=pagination.items,
                         pagination=pagination,
                         roles=roles,
                         search=search,
                         role_filter=role_filter,
                         status=status)


@admin_bp.route("/users/create", methods=["GET", "POST"])
@require_permission("admin.manage_users")
def user_create():
    form = UserCreateForm()
    form.roles.choices = [(r.id, r.display_name) for r in Role.query.order_by(Role.display_name).all()]
    
    if form.validate_on_submit():
        role_ids = form.roles.data
        user = services.create_user(form.data, role_ids, current_user.id)
        flash(f"User {user.username} created successfully.", "success")
        return redirect(url_for("admin.users"))
    
    return render_template("admin/users/create.html", form=form)


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@require_permission("admin.manage_users")
def user_edit(user_id):
    user = User.query.get_or_404(user_id)
    form = UserEditForm(original_user=user, obj=user)
    form.roles.choices = [(r.id, r.display_name) for r in Role.query.order_by(Role.display_name).all()]
    
    if request.method == "GET":
        form.roles.data = [r.id for r in user.roles]
    
    if form.validate_on_submit():
        role_ids = form.roles.data
        services.update_user(user, form.data, role_ids, current_user.id)
        flash(f"User {user.username} updated successfully.", "success")
        return redirect(url_for("admin.users"))
    
    return render_template("admin/users/edit.html", form=form, user=user)


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@require_permission("admin.manage_users")
def user_toggle(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot deactivate your own account.", "warning")
        return redirect(url_for("admin.users"))
    
    services.toggle_user_status(user, current_user.id)
    status = "activated" if user.is_active else "deactivated"
    flash(f"User {user.username} {status}.", "success")
    return redirect(url_for("admin.users"))


# ============ Hostel Management ============

@admin_bp.route("/hostels")
@require_permission("admin.manage_hostels")
def hostels():
    hostels_list = Hostel.query.order_by(Hostel.created_at.desc()).all()
    stats = services.get_hostel_stats()
    return render_template("admin/hostels/list.html", hostels=hostels_list, stats=stats)


@admin_bp.route("/hostels/create", methods=["GET", "POST"])
@require_permission("admin.manage_hostels")
def hostel_create():
    form = HostelForm()
    
    if form.validate_on_submit():
        # Get first institution or create one
        institution = Institution.query.first()
        if not institution:
            institution = Institution(name="Main Institution", code="MAIN", is_active=True)
            db.session.add(institution)
            db.session.flush()
        
        hostel = services.create_hostel(institution.id, form.data, current_user.id)
        flash(f"Hostel {hostel.name} created successfully.", "success")
        return redirect(url_for("admin.hostels"))
    
    return render_template("admin/hostels/create.html", form=form)


@admin_bp.route("/hostels/<int:hostel_id>")
@require_permission("admin.manage_hostels")
def hostel_view(hostel_id):
    hostel = Hostel.query.get_or_404(hostel_id)
    buildings = Building.query.filter_by(hostel_id=hostel_id).all()
    stats = services.get_hostel_stats(hostel_id)
    return render_template("admin/hostels/view.html", hostel=hostel, buildings=buildings, stats=stats)


@admin_bp.route("/hostels/<int:hostel_id>/buildings/create", methods=["GET", "POST"])
@require_permission("admin.manage_hostels")
def building_create(hostel_id):
    hostel = Hostel.query.get_or_404(hostel_id)
    form = BuildingForm()
    
    if form.validate_on_submit():
        building = services.create_building(hostel_id, form.data, current_user.id)
        flash(f"Building {building.name} created with {building.total_floors} floors.", "success")
        return redirect(url_for("admin.hostel_view", hostel_id=hostel_id))
    
    return render_template("admin/buildings/create.html", form=form, hostel=hostel)


@admin_bp.route("/buildings/<int:building_id>")
@require_permission("admin.manage_hostels")
def building_view(building_id):
    building = Building.query.get_or_404(building_id)
    floors = Floor.query.filter_by(building_id=building_id).order_by(Floor.floor_number).all()
    return render_template("admin/buildings/view.html", building=building, floors=floors)


@admin_bp.route("/floors/<int:floor_id>/rooms/create", methods=["GET", "POST"])
@require_permission("admin.manage_hostels")
def room_create(floor_id):
    floor = Floor.query.get_or_404(floor_id)
    form = RoomForm()
    
    if form.validate_on_submit():
        room = services.create_room(floor_id, form.data, current_user.id)
        flash(f"Room {room.room_number} created with {room.capacity} beds.", "success")
        return redirect(url_for("admin.building_view", building_id=floor.building_id))
    
    return render_template("admin/rooms/create.html", form=form, floor=floor)


# ============ Roles & Permissions ============

@admin_bp.route("/roles")
@require_permission("admin.manage_roles")
def roles():
    roles_list = Role.query.order_by(Role.name).all()
    return render_template("admin/roles/list.html", roles=roles_list)
