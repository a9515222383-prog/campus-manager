"""Check admin user permissions"""
import os
os.environ['FLASK_ENV'] = 'development'

from app import create_app, db
from app.models.user import User

app = create_app('development')

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    
    if not admin:
        print("❌ Admin user not found!")
        exit(1)
    
    print("=" * 60)
    print(f"User: {admin.username}")
    print(f"Email: {admin.email}")
    print(f"Active: {admin.is_active}")
    print(f"Verified: {admin.is_verified}")
    print("=" * 60)
    
    print(f"\nRoles ({len(admin.roles)}):")
    for role in admin.roles:
        print(f"  - {role.name} ({role.display_name})")
        print(f"    Permissions ({len(role.permissions)}):")
        for perm in role.permissions:
            print(f"      • {perm.name}")
    
    print("\n" + "=" * 60)
    print("Testing permission checks:")
    print(f"  has_role('admin'): {admin.has_role('admin')}")
    print(f"  has_permission('admin.view'): {admin.has_permission('admin.view')}")
    print(f"  has_permission('admin.manage_users'): {admin.has_permission('admin.manage_users')}")
    print("=" * 60)
