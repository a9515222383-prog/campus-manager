"""Fix admin permissions"""
import os
os.environ['FLASK_ENV'] = 'development'

from app import create_app, db
from app.models.user import User, Role, Permission

app = create_app('development')

with app.app_context():
    # Get admin role
    admin_role = Role.query.filter_by(name='admin').first()
    
    if not admin_role:
        print("❌ Admin role not found!")
        exit(1)
    
    # List of permissions needed
    permission_list = [
        ('admin.view', 'View Admin Dashboard', 'admin'),
        ('admin.manage_users', 'Manage Users', 'admin'),
        ('admin.manage_hostels', 'Manage Hostels', 'admin'),
        ('admin.manage_roles', 'Manage Roles', 'admin'),
        ('students.view', 'View Students', 'students'),
        ('students.manage', 'Manage Students', 'students'),
        ('gate_pass.view', 'View Gate Passes', 'gate_pass'),
        ('gate_pass.approve', 'Approve Gate Passes', 'gate_pass'),
        ('gate_pass.view_all', 'View All Gate Passes', 'gate_pass'),
        ('gate_pass.scan', 'Scan QR Codes', 'gate_pass'),
        ('finance.view', 'View Finance', 'finance'),
        ('finance.manage', 'Manage Finance', 'finance'),
        ('mess.view', 'View Mess', 'mess'),
        ('mess.manage', 'Manage Mess', 'mess'),
        ('complaints.view', 'View Complaints', 'complaints'),
        ('complaints.manage', 'Manage Complaints', 'complaints'),
        ('sports.view', 'View Sports', 'sports'),
        ('sports.manage', 'Manage Sports', 'sports'),
    ]
    
    # Create permissions if they don't exist
    created_count = 0
    for perm_name, perm_desc, perm_module in permission_list:
        perm = Permission.query.filter_by(name=perm_name).first()
        if not perm:
            perm = Permission(
                name=perm_name,
                description=perm_desc,
                module=perm_module
            )
            db.session.add(perm)
            created_count += 1
        
        # Add to admin role if not already there
        if perm not in admin_role.permissions:
            admin_role.permissions.append(perm)
    
    db.session.commit()
    
    print(f"✅ Created {created_count} new permissions")
    print(f"✅ Admin role now has {len(admin_role.permissions)} permissions")
    print("\nAdmin permissions:")
    for perm in admin_role.permissions:
        print(f"  - {perm.name}")
    
    # Verify admin user has the role
    admin_user = User.query.filter_by(username='admin').first()
    if admin_user:
        if admin_role not in admin_user.roles:
            admin_user.roles.append(admin_role)
            db.session.commit()
            print("\n✅ Assigned admin role to admin user")
        print(f"\n✅ Admin user '{admin_user.username}' has {len(admin_user.roles)} role(s)")
    else:
        print("\n⚠️  Admin user not found!")
