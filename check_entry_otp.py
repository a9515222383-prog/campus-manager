"""
Quick script to check entry OTP status in the database
"""

from app import create_app, db
from app.models.gate_pass import GatePass

app = create_app()

with app.app_context():
    print("\n" + "="*60)
    print("ENTRY OTP STATUS CHECK")
    print("="*60)
    
    # Get all active gate passes
    active_passes = GatePass.query.filter(
        GatePass.status.in_(['active', 'overdue'])
    ).all()
    
    if not active_passes:
        print("\n❌ No active gate passes found")
        print("   Student must exit first before generating entry OTP")
    else:
        print(f"\n✓ Found {len(active_passes)} active gate pass(es):\n")
        
        for gp in active_passes:
            print(f"Gate Pass #{gp.id}")
            print(f"  Student: {gp.student.user.full_name}")
            print(f"  Status: {gp.status}")
            print(f"  Exit OTP: {gp.otp_code}")
            print(f"  Entry OTP: {gp.entry_otp_code if gp.entry_otp_code else '❌ NOT GENERATED YET'}")
            print(f"  Exit Time: {gp.exit_time}")
            print(f"  Entry Time: {gp.entry_time if gp.entry_time else 'Not entered yet'}")
            
            if gp.entry_otp_code:
                print(f"  ✓ Entry OTP ready: {gp.entry_otp_code}")
            else:
                print(f"  ⚠️  Student needs to click 'I'm at Gate' button to generate entry OTP")
            print()
    
    # Check approved passes
    approved_passes = GatePass.query.filter_by(status='approved').all()
    if approved_passes:
        print(f"\n📋 Found {len(approved_passes)} approved gate pass(es) (not yet exited):")
        for gp in approved_passes:
            print(f"  Gate Pass #{gp.id} - {gp.student.user.full_name}")
            print(f"    Exit OTP: {gp.otp_code}")
            print()
    
    print("="*60)
    print("\n💡 TROUBLESHOOTING:")
    print("  1. Student must EXIT first (status = 'active')")
    print("  2. Student must click 'I'm at Gate' button to generate entry OTP")
    print("  3. Then use the entry OTP (different from exit OTP) to enter")
    print("="*60 + "\n")
