import pytest
from app import create_app
from app.extensions import db as _db
from app.models.user import User, Role, Permission
from app.models.hostel import Institution, Hostel
from flask_login import login_user


@pytest.fixture(scope="session")
def app():
    app = create_app("testing")
    with app.app_context():
        _db.create_all()
        _seed_test_data()
        yield app
        _db.drop_all()


@pytest.fixture(scope="session")
def db(app):
    return _db


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def test_user(app):
    """Get test student user"""
    with app.app_context():
        return User.query.filter_by(email="student@example.com").first()


@pytest.fixture()
def admin_user(app):
    """Get admin user (for authentication within request context)"""
    with app.app_context():
        return User.query.filter_by(email="admin@example.com").first()


@pytest.fixture()
def test_hostel(app, db):
    """Create test hostel"""
    with app.app_context():
        institution = Institution.query.first()
        if not institution:
            institution = Institution(name="Test Institution", code="TEST", is_active=True)
            db.session.add(institution)
            db.session.commit()
        
        hostel = Hostel.query.filter_by(code="TST").first()
        if not hostel:
            hostel = Hostel(
                institution_id=institution.id,
                name="Test Hostel",
                code="TST",
                gender="male",
                total_capacity=100,
                is_active=True
            )
            db.session.add(hostel)
            db.session.commit()
        return hostel


def _seed_test_data():
    """Create minimal test fixtures. Must be called inside an app context."""

    # --- Permissions ---
    perm_names = [
        ("admin", "admin.view"),
        ("admin", "admin.manage_users"),
        ("admin", "admin.manage_hostels"),
        ("admin", "admin.manage_roles"),
        ("students", "students.own"),
        ("gate_pass", "gate_pass.apply"),
        ("gate_pass", "gate_pass.approve"),
        ("finance", "finance.own"),
    ]
    perms = {}
    for module, name in perm_names:
        p = Permission.query.filter_by(name=name).first()
        if not p:
            p = Permission(name=name, description=name, module=module)
            _db.session.add(p)
    _db.session.flush()
    for _, name in perm_names:
        perms[name] = Permission.query.filter_by(name=name).first()

    # --- Roles ---
    roles_def = {
        "super_admin": list(perms.values()),
        "student": [perms["students.own"], perms["gate_pass.apply"], perms["finance.own"]],
        "warden": [perms["gate_pass.approve"]],
    }
    for role_name, role_perms in roles_def.items():
        r = Role.query.filter_by(name=role_name).first()
        if not r:
            r = Role(name=role_name, display_name=role_name.replace("_", " ").title(), is_system_role=True)
            _db.session.add(r)
            _db.session.flush()
        r.permissions = [p for p in role_perms if p is not None]
    _db.session.flush()

    # --- Users ---
    admin_role = Role.query.filter_by(name="super_admin").first()
    student_role = Role.query.filter_by(name="student").first()

    users_def = [
        ("admin@example.com",   "test_admin",    "Test",     "Admin",   True,  "TestAdmin123!",   [admin_role]),
        ("student@example.com", "test_student",  "Test",     "Student", True,  "TestStudent123!", [student_role]),
        ("inactive@example.com","inactive_user", "Inactive", "User",    False, "Inactive123!",    []),
    ]
    for email, username, first, last, active, pw, user_roles in users_def:
        u = User.query.filter_by(email=email).first()
        if not u:
            u = User(
                email=email,
                username=username,
                first_name=first,
                last_name=last,
                is_active=active,
                is_verified=active,
            )
            u.set_password(pw)
            u.roles = [r for r in user_roles if r is not None]
            _db.session.add(u)

    _db.session.commit()
