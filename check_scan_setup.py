"""
Check scan setup and permissions
"""
from app import create_app
from app.models.gate_pass import GatePass
from app.models.user import User

app = create_app()

with app.app_context():
    print("\n=== CHECKING SCAN SETUP ===\n")
    
    # Check approved gate passes
    approved = GatePass.query.filter(GatePass.status.in_(['approved', 'active'])).all()
    print(f"Approved/Active gate passes: {len(approved)}")
    
    if approved:
        for gp in approved:
            print(f"  - Pass #{gp.id}: {gp.student.user.full_name}")
            print(f"    Status: {gp.status}")
            print(f"    QR: {gp.qr_code[:20] if gp.qr_code else 'None'}...")
            print(f"    OTP: {gp.otp_code if gp.otp_code else 'None'}")
            print()
    
    # Check security user
    security = User.query.filter_by(email="security@hostelos.local").first()
    
    if security:
        print(f"Security user: {security.full_name}")
        print(f"Roles: {[r.name for r in security.roles]}")
        
        # Check permissions
        all_perms = set()
        for role in security.roles:
            all_perms.update([p.name for p in role.permissions])
        
        print(f"Permissions: {sorted(all_perms)}")
        print(f"\nHas 'gate_pass.scan': {'gate_pass.scan' in all_perms}")
    else:
        print("❌ Security user not found!")
    
    print("\n=== END CHECK ===\n")
