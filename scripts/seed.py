"""
Development seed script.
Creates an institution, default roles with permissions, and a super-admin account.
Usage: flask --app app.py shell < scripts/seed.py
  OR:  python scripts/seed.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from app import create_app
from app.extensions import db
from app.models.user import User, Role, Permission
from app.models.hostel import Institution

ROLES = [
    ("super_admin",      "Super Admin",          "Full system access"),
    ("hostel_admin",     "Hostel Admin",          "Manages one or more hostels"),
    ("warden",           "Warden",                "Hostel warden"),
    ("security",         "Security",              "Gate & security operations"),
    ("student",          "Student",               "Resident student"),
    ("mess_manager",     "Mess Manager",          "Mess operations"),
    ("sports_manager",   "PT / Sports Manager",   "Sports facilities"),
    ("accountant",       "Accountant",            "Finance & fees"),
    ("maintenance_staff","Maintenance Staff",      "Maintenance & repairs"),
    ("parent",           "Parent / Guardian",     "Optional guardian view"),
    ("auditor",          "Auditor",               "Read-only audit role"),
]

PERMISSIONS = [
    # module, name, description
    ("admin",        "admin.view",            "View admin panel"),
    ("admin",        "admin.manage_users",    "Create/edit/deactivate users"),
    ("admin",        "admin.manage_roles",    "Manage roles and permissions"),
    ("admin",        "admin.manage_hostels",  "Configure hostels and buildings"),
    ("admin",        "admin.audit_logs",      "View audit logs"),
    ("students",     "students.view",         "View student records"),
    ("students",     "students.manage",       "Create and edit students"),
    ("students",     "students.own",          "View own student record"),
    ("rooms",        "rooms.view",            "View room availability"),
    ("rooms",        "rooms.manage",          "Allocate and transfer rooms"),
    ("gate_pass",    "gate_pass.apply",       "Submit gate pass requests"),
    ("gate_pass",    "gate_pass.approve",     "Approve/reject gate passes"),
    ("gate_pass",    "gate_pass.scan",        "Scan QR codes at gate"),
    ("gate_pass",    "gate_pass.view_all",    "View all gate passes"),
    ("finance",      "finance.view",          "View financial records"),
    ("finance",      "finance.manage",        "Post payments and manage fees"),
    ("finance",      "finance.own",           "View own fee records"),
    ("mess",         "mess.view",             "View mess menu and attendance"),
    ("mess",         "mess.manage",           "Manage menu and inventory"),
    ("complaints",   "complaints.submit",     "Submit complaints"),
    ("complaints",   "complaints.manage",     "Assign and resolve complaints"),
    ("sports",       "sports.book",           "Book sports facilities"),
    ("sports",       "sports.manage",         "Manage facilities and schedules"),
    ("reports",      "reports.view",          "View analytics and reports"),
    ("reports",      "reports.export",        "Export reports to CSV/Excel"),
]

ROLE_PERMISSIONS = {
    "super_admin": [p[1] for p in PERMISSIONS],
    "hostel_admin": [
        "admin.view", "admin.manage_users", "admin.manage_hostels",
        "students.view", "students.manage",
        "rooms.view", "rooms.manage",
        "gate_pass.approve", "gate_pass.view_all",
        "finance.view", "finance.manage",
        "mess.view", "mess.manage",
        "complaints.manage",
        "sports.manage",
        "reports.view", "reports.export",
    ],
    "warden": [
        "students.view", "rooms.view",
        "gate_pass.approve", "gate_pass.view_all",
        "complaints.manage",
        "reports.view",
    ],
    "security": [
        "gate_pass.scan", "gate_pass.view_all",
    ],
    "student": [
        "students.own", "rooms.view",
        "gate_pass.apply",
        "finance.own",
        "mess.view",
        "complaints.submit",
        "sports.book",
    ],
    "mess_manager": [
        "mess.view", "mess.manage",
        "reports.view",
    ],
    "sports_manager": [
        "sports.book", "sports.manage",
        "reports.view",
    ],
    "accountant": [
        "finance.view", "finance.manage",
        "reports.view", "reports.export",
    ],
    "maintenance_staff": [
        "complaints.manage",
    ],
    "parent": [
        "students.own",
        "finance.own",
    ],
    "auditor": [
        "admin.view", "admin.audit_logs",
        "students.view", "rooms.view",
        "gate_pass.view_all",
        "finance.view",
        "reports.view",
    ],
}


def seed():
    app = create_app("development")
    with app.app_context():
        print("Creating tables...")
        db.create_all()

        # Permissions
        perm_map = {}
        for module, name, desc in PERMISSIONS:
            p = Permission.query.filter_by(name=name).first()
            if not p:
                p = Permission(name=name, description=desc, module=module)
                db.session.add(p)
            perm_map[name] = p
        db.session.flush()

        # Roles
        role_map = {}
        for name, display, desc in ROLES:
            r = Role.query.filter_by(name=name).first()
            if not r:
                r = Role(name=name, display_name=display, description=desc, is_system_role=True)
                db.session.add(r)
            # Assign permissions
            r.permissions = [perm_map[p] for p in ROLE_PERMISSIONS.get(name, []) if p in perm_map]
            role_map[name] = r
        db.session.flush()

        # Institution
        inst = Institution.query.filter_by(code="DEMO").first()
        if not inst:
            inst = Institution(
                name="Demo College",
                code="DEMO",
                city="Bangalore",
                state="Karnataka",
                email="admin@democollege.edu",
            )
            db.session.add(inst)

        # Super admin user
        admin_email = os.environ.get("SEED_ADMIN_EMAIL", "admin@hostelos.local")
        admin_password = os.environ.get("SEED_ADMIN_PASSWORD", "ChangeMe123!")
        admin = User.query.filter_by(email=admin_email).first()
        if not admin:
            admin = User(
                email=admin_email,
                username="superadmin",
                first_name="Super",
                last_name="Admin",
                is_active=True,
                is_verified=True,
            )
            admin.set_password(admin_password)
            admin.roles = [role_map["super_admin"]]
            db.session.add(admin)
            print(f"Created super admin: {admin_email}")
        else:
            print(f"Super admin already exists: {admin_email}")

        # Sample student users (for Stage 3)
        from app.models.student import StudentProfile
        from app.models.hostel import Hostel, Building, Floor, Room, Bed
        from datetime import date
        
        # Create 3 sample students if they don't exist
        students_data = [
            ("student1@example.com", "student1", "Rahul", "Sharma", "CS2021001", "9515222383", "Mr. Sharma"),
            ("student2@example.com", "student2", "Priya", "Patel", "CS2021002", "9876543210", "Mr. Patel"),
            ("student3@example.com", "student3", "Amit", "Kumar", "CS2021003", "9876543211", "Mrs. Kumar"),
        ]
        
        for email, username, first, last, roll, parent_phone, parent_name in students_data:
            user = User.query.filter_by(email=email).first()
            if not user:
                user = User(
                    email=email,
                    username=username,
                    first_name=first,
                    last_name=last,
                    is_active=True,
                    is_verified=True,
                    phone="9876543210"
                )
                user.set_password("Student123!")
                user.roles = [role_map["student"]]
                db.session.add(user)
                db.session.flush()
                
                # Create student profile with parent phone
                profile = StudentProfile(
                    user_id=user.id,
                    roll_number=roll,
                    department="Computer Science",
                    year=3,
                    course="B.Tech",
                    date_of_birth=date(2003, 1, 15),
                    blood_group="O+",
                    emergency_contact_name=parent_name,
                    emergency_contact_phone=parent_phone,
                    emergency_contact_relation="Father",
                    parent_name=parent_name,
                    parent_phone=parent_phone,
                    permanent_address="123 Sample Street, City",
                )
                db.session.add(profile)
                print(f"Created student: {email} with parent phone: {parent_phone}")
            else:
                # Update existing student with parent phone if not set
                profile = user.student_profile
                if profile and not profile.parent_phone:
                    profile.parent_phone = parent_phone
                    profile.parent_name = parent_name
                    profile.emergency_contact_phone = parent_phone
                    profile.emergency_contact_name = parent_name
                    print(f"Updated student {email} with parent phone: {parent_phone}")

        # Create Warden user
        warden_email = "warden@hostelos.local"
        warden = User.query.filter_by(email=warden_email).first()
        if not warden:
            warden = User(
                email=warden_email,
                username="warden1",
                first_name="John",
                last_name="Warden",
                is_active=True,
                is_verified=True,
                phone="9876543211"
            )
            warden.set_password("Warden123!")
            warden.roles = [role_map["warden"]]
            db.session.add(warden)
            print(f"Created warden: {warden_email}")
        else:
            print(f"Warden already exists: {warden_email}")

        # Create Security user
        security_email = "security@hostelos.local"
        security = User.query.filter_by(email=security_email).first()
        if not security:
            security = User(
                email=security_email,
                username="security1",
                first_name="Mike",
                last_name="Security",
                is_active=True,
                is_verified=True,
                phone="9876543212"
            )
            security.set_password("Security123!")
            security.roles = [role_map["security"]]
            db.session.add(security)
            print(f"Created security: {security_email}")
        else:
            print(f"Security already exists: {security_email}")

        # Create Mess Manager user
        mess_email = "mess@hostelos.local"
        mess = User.query.filter_by(email=mess_email).first()
        if not mess:
            mess = User(
                email=mess_email,
                username="messmgr1",
                first_name="Sarah",
                last_name="Manager",
                is_active=True,
                is_verified=True,
                phone="9876543213"
            )
            mess.set_password("Mess123!")
            mess.roles = [role_map["mess_manager"]]
            db.session.add(mess)
            print(f"Created mess manager: {mess_email}")
        else:
            print(f"Mess manager already exists: {mess_email}")

        # Create Accountant user
        accountant_email = "accountant@hostelos.local"
        accountant = User.query.filter_by(email=accountant_email).first()
        if not accountant:
            accountant = User(
                email=accountant_email,
                username="accountant1",
                first_name="David",
                last_name="Finance",
                is_active=True,
                is_verified=True,
                phone="9876543214"
            )
            accountant.set_password("Account123!")
            accountant.roles = [role_map["accountant"]]
            db.session.add(accountant)
            print(f"Created accountant: {accountant_email}")
        else:
            print(f"Accountant already exists: {accountant_email}")

        db.session.commit()
        print("Seed completed successfully.")


if __name__ == "__main__":
    seed()
