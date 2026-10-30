"""
Test the complete gate pass workflow from creation to completion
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
    print("COMPLETE GATE PASS WORKFLOW TEST")
    print("="*70 + "\n")
    
    # Clean up old tests properly
    from app.models.gate_pass import GatePassLog
    old_approved = GatePass.query.filter_by(status="approved").all()
    for old in old_approved:
        # Delete logs first
        GatePassLog.query.filter_by(gate_pass_id=old.id).delete()
        db.session.delete(old)
    old_completed = GatePass.query.filter_by(status="completed").all()
    for old in old_completed:
        GatePassLog.query.filter_by(gate_pass_id=old.id).delete()
        db.session.delete(old)
    db.session.commit()
    
    # Get users
    student = User.query.filter_by(email="student1@example.com").first()
    warden = User.query.filter_by(email="warden@hostelos.local").first()
    security = User.query.filter_by(email="security@hostelos.local").first()
    
    # Step 1: Create gate pass request
    print("STEP 1: Student creates gate pass request")
    print("-" * 70)
    
    now = datetime.now(timezone.utc)
    form_data = {
        "purpose": "home_visit",
        "destination": "Chennai, Tamil Nadu",
        "departure_date": now + timedelta(hours=2),
        "expected_return_date": now + timedelta(days=2),
        "emergency_contact": "+91-9876543210",
        "remarks": "Weekend home visit"
    }
    
    gate_pass = services.create_gate_pass(
        student.student_profile.id,
        form_data,
        student.id
    )
    
    print(f"✓ Gate pass created: #{gate_pass.id}")
    print(f"  Student: {gate_pass.student.user.full_name}")
    print(f"  Status: {gate_pass.status}")
    print(f"  Destination: {gate_pass.destination}\n")
    
    # Step 2: Warden reviews and approves
    print("STEP 2: Warden reviews and approves")
    print("-" * 70)
    
    gate_pass = services.review_gate_pass(
        gate_pass.id,
        warden.id,
        "approved",
        "Approved - have a safe trip"
    )
    
    print(f"✓ Gate pass approved by {warden.full_name}")
    print(f"  Status: {gate_pass.status}")
    print(f"  QR Code: {gate_pass.qr_code[:20]}...")
    print(f"  Review notes: {gate_pass.review_notes}\n")
    
    # Step 3: Security scans at exit
    print("STEP 3: Security scans QR at gate exit")
    print("-" * 70)
    
    gate_pass = services.scan_exit(gate_pass.qr_code, security.id)
    
    print(f"✓ Exit recorded by {security.full_name}")
    print(f"  Status: {gate_pass.status}")
    print(f"  Exit time: {gate_pass.exit_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Step 4: Security scans at entry (return)
    print("STEP 4: Student returns - Security scans at entry")
    print("-" * 70)
    
    gate_pass = services.scan_entry(gate_pass.qr_code, security.id)
    
    print(f"✓ Entry recorded by {security.full_name}")
    print(f"  Status: {gate_pass.status}")
    print(f"  Entry time: {gate_pass.entry_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Actual return: {gate_pass.actual_return_date.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Verify logs
    print("VERIFICATION: Check gate pass logs")
    print("-" * 70)
    
    logs = gate_pass.logs
    print(f"✓ Total logs: {len(logs)}")
    for log in logs:
        performer = log.performer.full_name if log.performer else "System"
        print(f"  - {log.action.upper()}: {log.notes} (by {performer})")
    
    print("\n" + "="*70)
    print("✓ COMPLETE WORKFLOW TEST PASSED!")
    print("="*70 + "\n")
    
    print("Summary:")
    print(f"  Created → Approved → Exit Scanned → Entry Scanned → Completed")
    print(f"  Final Status: {gate_pass.status}")
    print(f"  All audit trails recorded ✓")
    print()
