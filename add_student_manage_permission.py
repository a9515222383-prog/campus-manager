#!/usr/bin/env python3
"""Add students.manage permission to warden role"""

from app import create_app
from app.extensions import db
from app.models.user import Permission, Role

app = create_app()

with app.app_context():
    print("=" * 60)
    print("ADDING STUDENT MANAGEMENT PERMISSION")
    print("=" * 60)
    
    # Check if permission exists
    perm = Permission.query.filter_by(name="students.manage").first()
    
    if not perm:
        # Create the permission
        perm = Permission(
            name="students.manage",
            description="Manage student profiles (create, edit, delete)",
            module="students"
        )
        db.session.add(perm)
        print("\n✓ Created permission: students.manage")
    else:
        print("\n✓ Permission already exists: students.manage")
    
    # Add to warden role
    warden_role = Role.query.filter_by(name="warden").first()
    
    if warden_role:
        if perm not in warden_role.permissions:
            warden_role.permissions.append(perm)
            print("✓ Added permission to warden role")
        else:
            print("✓ Warden already has this permission")
    else:
        print("✗ Warden role not found!")
    
    # Add to hostel_admin role
    admin_role = Role.query.filter_by(name="hostel_admin").first()
    
    if admin_role:
        if perm not in admin_role.permissions:
            admin_role.permissions.append(perm)
            print("✓ Added permission to hostel_admin role")
        else:
            print("✓ Hostel admin already has this permission")
    else:
        print("✗ Hostel admin role not found!")
    
    db.session.commit()
    
    print("\n" + "=" * 60)
    print("✅ PERMISSION SETUP COMPLETE!")
    print("=" * 60)
    print("\nWardens can now:")
    print("  • View all student profiles")
    print("  • Add new students")
    print("  • Edit student information")
    print("  • Delete students")
    print("\nAccess via: Sidebar > Manage Students")
    print("=" * 60)
