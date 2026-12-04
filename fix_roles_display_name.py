"""
Fix roles that don't have display_name set
Run this once to update existing roles
"""
import os
os.environ.setdefault('FLASK_ENV', 'production')

from app import create_app, db
from app.models import Role

def fix_roles():
    """Add display_name to roles that don't have it"""
    app = create_app('production')
    
    with app.app_context():
        print("🔧 Fixing roles...")
        
        # Map role names to display names
        display_names = {
            'admin': 'Administrator',
            'warden': 'Warden',
            'student': 'Student',
            'gate_security': 'Gate Security',
            'mess_manager': 'Mess Manager',
            'sports_incharge': 'Sports Incharge',
            'maintenance': 'Maintenance Staff',
            'parent': 'Parent/Guardian',
        }
        
        roles = Role.query.all()
        fixed = 0
        
        for role in roles:
            if not role.display_name:
                # Set display_name from mapping or capitalize name
                role.display_name = display_names.get(role.name, role.name.replace('_', ' ').title())
                fixed += 1
                print(f"  ✅ Fixed role: {role.name} → {role.display_name}")
        
        if fixed > 0:
            db.session.commit()
            print(f"\n✅ Fixed {fixed} roles")
        else:
            print("✅ All roles already have display_name")

if __name__ == '__main__':
    try:
        fix_roles()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
