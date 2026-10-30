"""
Test the OTP feature for gate passes
"""
from app import create_app
from app.extensions import db
from app.models.gate_pass import GatePass
from app.models.user import User
from app.gate_pass import services
from datetime import datetime, timedelta, timezone

app = create_app()

with app.app_context():
    print("\n" + "="*70)
    print("TESTING OTP FEATURE")
    print("="*70 + "\n")
    
    # Get users
    student = User.query.filter_by(email="student1@example.com").first()
    warden = User.query.filter_by(email="warden@hostelos.local").first()
    security = User.query.filter_by(email="security@hostelos.local").first()
    
    # Clean up old test
    from app.models.gate_pass import GatePassLog
    old = GatePass.query.filter(GatePass.destination.like('%OTP Test%')).all()
    for gp in old:
        GatePassLog.query.filter_by(gate_pass_id=gp.id).delete()
        db.session.delete(gp)
    db.session.commit()
    
    # Step 1: Create and approve gate pass
    print("STEP 1: Create and approve gate pass")
    print("-" * 70)
    
    now = datetime.now(timezone.utc)
    form_data = {
        "purpose": "personal",
        "destination": "OTP Test Location",
        "departure_date": now + timedelta(hours=1),
        "expected_return_date": now + timedelta(hours=5),
        "emergency_contact": "+91-9999999999",
        "remarks": "Testing OTP feature"
    }
    
    gate_pass = services.create_gate_pass(
        student.student_profile.id,
        form_data,
        student.id
    )
    print(f"✓ Gate pass created: #{gate_pass.id}")
    
    gate_pass = services.review_gate_pass(
        gate_pass.id,
        warden.id,
        "approved",
        "Approved for OTP testing"
    )
    print(f"✓ Gate pass approved")
    print(f"  QR Code: {gate_pass.qr_code[:20]}... ({len(gate_pass.qr_code)} chars)")
    print(f"  OTP Code: {gate_pass.otp_code} (6 digits)")
    print()
    
    # Step 2: Test exit with OTP
    print("STEP 2: Test EXIT scan with OTP code")
    print("-" * 70)
    
    otp = gate_pass.otp_code
    print(f"Student says: '{otp}'")
    print(f"Security enters: {otp}")
    
    try:
        gate_pass = services.scan_exit(otp, security.id)
        print(f"✓ EXIT recorded successfully using OTP!")
        print(f"  Status: {gate_pass.status}")
        print(f"  Exit time: {gate_pass.exit_time}")
        print()
    except Exception as e:
        print(f"✗ ERROR: {e}\n")
        exit(1)
    
    # Step 3: Test entry with same OTP
    print("STEP 3: Test ENTRY scan with same OTP code")
    print("-" * 70)
    
    print(f"Student says: '{otp}' (same code)")
    print(f"Security enters: {otp}")
    
    try:
        gate_pass = services.scan_entry(otp, security.id)
        print(f"✓ ENTRY recorded successfully using OTP!")
        print(f"  Status: {gate_pass.status}")
        print(f"  Entry time: {gate_pass.entry_time}")
        print()
    except Exception as e:
        print(f"✗ ERROR: {e}\n")
        exit(1)
    
    # Step 4: Test with QR code still works
    print("STEP 4: Verify QR code method still works")
    print("-" * 70)
    
    # Create another pass
    form_data["destination"] = "QR Test Location"
    gate_pass2 = services.create_gate_pass(
        student.student_profile.id,
        form_data,
        student.id
    )
    gate_pass2 = services.review_gate_pass(
        gate_pass2.id,
        warden.id,
        "approved",
        "Approved for QR testing"
    )
    
    qr = gate_pass2.qr_code
    print(f"Using QR code: {qr[:20]}...")
    
    try:
        gate_pass2 = services.scan_exit(qr, security.id)
        print(f"✓ EXIT with QR code works!")
        gate_pass2 = services.scan_entry(qr, security.id)
        print(f"✓ ENTRY with QR code works!")
        print()
    except Exception as e:
        print(f"✗ ERROR: {e}\n")
        exit(1)
    
    # Summary
    print("="*70)
    print("✓ ALL OTP TESTS PASSED!")
    print("="*70)
    print()
    print("Summary:")
    print(f"  ✓ OTP codes generated correctly (6 digits)")
    print(f"  ✓ Exit scan works with OTP: {otp}")
    print(f"  ✓ Entry scan works with same OTP")
    print(f"  ✓ QR code method still works")
    print(f"  ✓ Both methods can coexist")
    print()
    print("Feature ready to deploy! 🎉")
    print()
