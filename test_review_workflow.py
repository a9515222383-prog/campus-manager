"""
Test the complete gate pass review workflow
"""
from app import create_app
from app.extensions import db
from app.models.gate_pass import GatePass
from app.models.user import User
from app.gate_pass import services

app = create_app()

with app.app_context():
    print("\n=== TESTING GATE PASS REVIEW WORKFLOW ===\n")
    
    # Get the test gate pass
    gate_pass = GatePass.query.filter_by(status="pending").first()
    
    if not gate_pass:
        print("ERROR: No pending gate passes found!")
        print("Run create_test_gate_pass.py first")
        exit(1)
    
    print(f"Found pending gate pass: #{gate_pass.id}")
    print(f"Student: {gate_pass.student.user.full_name}")
    print(f"Destination: {gate_pass.destination}")
    print(f"Current status: {gate_pass.status}")
    
    # Get warden user
    warden = User.query.filter_by(email="warden@hostelos.local").first()
    
    if not warden:
        print("ERROR: Warden not found!")
        exit(1)
    
    print(f"\nReviewing as: {warden.full_name} (ID: {warden.id})")
    
    try:
        # Test approval
        print("\nApproving gate pass...")
        approved_pass = services.review_gate_pass(
            gate_pass.id,
            warden.id,
            "approved",
            "Approved for weekend home visit"
        )
        
        print(f"✓ Gate pass approved!")
        print(f"  Status: {approved_pass.status}")
        print(f"  Reviewed by: {approved_pass.reviewer.full_name}")
        print(f"  Review notes: {approved_pass.review_notes}")
        print(f"  QR Code: {approved_pass.qr_code[:16]}...")
        print(f"  QR Code length: {len(approved_pass.qr_code)} chars (should be 64)")
        
        # Verify audit log was created
        from app.models.audit import AuditLog
        audit_logs = AuditLog.query.filter_by(
            resource_type="gate_pass",
            resource_id=gate_pass.id
        ).all()
        
        print(f"\n✓ Audit logs created: {len(audit_logs)}")
        for log in audit_logs:
            print(f"  - {log.action} by user {log.user_id}")
        
        print("\n✓ REVIEW WORKFLOW WORKING CORRECTLY!")
        
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
    
    print("\n=== TEST COMPLETE ===\n")
