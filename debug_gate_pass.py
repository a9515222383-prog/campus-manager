"""
Debug script to check gate pass workflow
Run this to check if gate passes exist and can be queried
"""
from app import create_app
from app.extensions import db
from app.models.gate_pass import GatePass
from app.models.student import StudentProfile
from app.models.user import User

app = create_app()

with app.app_context():
    print("\n=== DEBUGGING GATE PASS WORKFLOW ===\n")
    
    # Check all gate passes
    all_passes = GatePass.query.all()
    print(f"Total gate passes in database: {len(all_passes)}")
    
    # Check pending gate passes
    pending_passes = GatePass.query.filter_by(status="pending").all()
    print(f"Pending gate passes: {len(pending_passes)}")
    
    if pending_passes:
        print("\nPending gate pass details:")
        for gp in pending_passes:
            print(f"\n  Pass ID: {gp.id}")
            print(f"  Student ID: {gp.student_id}")
            print(f"  Status: {gp.status}")
            print(f"  Purpose: {gp.purpose}")
            print(f"  Destination: {gp.destination}")
            
            # Check if student exists
            if gp.student:
                print(f"  Student Profile ID: {gp.student.id}")
                print(f"  Roll Number: {gp.student.roll_number}")
                
                # Check if user exists
                if gp.student.user:
                    print(f"  User ID: {gp.student.user.id}")
                    print(f"  User Name: {gp.student.user.full_name}")
                    print(f"  User Email: {gp.student.user.email}")
                else:
                    print(f"  ERROR: No user found for student!")
            else:
                print(f"  ERROR: No student profile found!")
    
    # Check all students
    print(f"\n\nTotal students: {StudentProfile.query.count()}")
    students = StudentProfile.query.all()
    for student in students:
        print(f"\n  Student ID: {student.id}")
        print(f"  Roll: {student.roll_number}")
        print(f"  User ID: {student.user_id}")
        if student.user:
            print(f"  User: {student.user.full_name}")
        print(f"  Gate passes: {len(student.gate_passes)}")
    
    # Check warden user
    print("\n\nChecking warden account:")
    warden = User.query.filter_by(email="warden@hostelos.local").first()
    if warden:
        print(f"  Warden ID: {warden.id}")
        print(f"  Name: {warden.full_name}")
        print(f"  Roles: {[r.name for r in warden.roles]}")
        
        # Check permissions
        all_perms = set()
        for role in warden.roles:
            all_perms.update([p.name for p in role.permissions])
        print(f"  Permissions: {sorted(all_perms)}")
        print(f"  Has gate_pass.approve: {'gate_pass.approve' in all_perms}")
    else:
        print("  ERROR: Warden not found!")
    
    print("\n=== END DEBUG ===\n")
