"""
Create a test gate pass to verify the workflow
Run this to test if pending gate passes show up for warden
"""
from app import create_app
from app.extensions import db
from app.models.gate_pass import GatePass
from app.models.student import StudentProfile
from app.models.user import User
from datetime import datetime, timedelta, timezone

app = create_app()

with app.app_context():
    print("\n=== CREATING TEST GATE PASS ===\n")
    
    # Get first student
    student = StudentProfile.query.first()
    if not student:
        print("ERROR: No students found! Run seed script first.")
        exit(1)
    
    print(f"Creating gate pass for: {student.user.full_name} ({student.roll_number})")
    
    # Create a gate pass
    now = datetime.now(timezone.utc)
    gate_pass = GatePass(
        student_id=student.id,
        purpose="home_visit",
        destination="Mumbai, Maharashtra",
        departure_date=now + timedelta(days=1),
        expected_return_date=now + timedelta(days=3),
        emergency_contact="+91-9876543210",
        remarks="Going home for weekend",
        status="pending"
    )
    
    db.session.add(gate_pass)
    db.session.commit()
    
    print(f"✓ Gate pass created! ID: {gate_pass.id}")
    print(f"  Status: {gate_pass.status}")
    print(f"  Departure: {gate_pass.departure_date}")
    print(f"  Return: {gate_pass.expected_return_date}")
    
    # Verify it shows in pending
    pending = GatePass.query.filter_by(status="pending").count()
    print(f"\n✓ Total pending gate passes: {pending}")
    
    print("\nNow login as warden and check /gate-pass/pending")
    print("Warden: warden@hostelos.local / Warden123!")
    
    print("\n=== DONE ===\n")
