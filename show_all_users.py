"""Show all users and their details"""
import os
os.environ['FLASK_ENV'] = 'development'

from app import create_app, db
from app.models.user import User

app = create_app('development')

with app.app_context():
    users = User.query.all()
    
    print("=" * 80)
    print(f"ALL USERS IN DATABASE ({len(users)} total)")
    print("=" * 80)
    
    if not users:
        print("❌ No users found in database!")
        exit(0)
    
    for idx, user in enumerate(users, 1):
        print(f"\n{'='*80}")
        print(f"USER #{idx}")
        print(f"{'='*80}")
        print(f"Username:     {user.username}")
        print(f"Email:        {user.email}")
        print(f"Full Name:    {user.full_name}")
        print(f"Active:       {'✅ Yes' if user.is_active else '❌ No'}")
        print(f"Verified:     {'✅ Yes' if user.is_verified else '❌ No'}")
        print(f"Phone:        {user.phone or 'Not set'}")
        print(f"Created:      {user.created_at.strftime('%Y-%m-%d %H:%M') if user.created_at else 'Unknown'}")
        
        # Show roles
        if user.roles:
            print(f"\nRoles ({len(user.roles)}):")
            for role in user.roles:
                print(f"  • {role.display_name} ({role.name})")
        else:
            print(f"\nRoles: ⚠️  No roles assigned")
        
        # Show if this is a known test account
        if user.username == 'admin':
            print(f"\n🔑 PASSWORD: admin123")
            print("   (This is the admin account we created)")
    
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total Users:    {len(users)}")
    print(f"Active Users:   {sum(1 for u in users if u.is_active)}")
    print(f"Inactive Users: {sum(1 for u in users if not u.is_active)}")
    print(f"With Roles:     {sum(1 for u in users if u.roles)}")
    print(f"Without Roles:  {sum(1 for u in users if not u.roles)}")
    print("=" * 80)
    
    print("\n📝 KNOWN LOGIN CREDENTIALS:")
    print("=" * 80)
    print("Username: admin")
    print("Password: admin123")
    print("Role:     Administrator")
    print("=" * 80)
    print("\nNote: Other users' passwords are hashed and cannot be retrieved.")
    print("      If you need to login as another user, you'll need to reset")
    print("      their password using a password reset script.")
