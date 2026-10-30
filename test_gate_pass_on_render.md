# How to Create Test Gate Pass Data on Render

If you want to test the pending view on Render before fixing the form, you can create test data directly in the Render database.

## Steps

### 1. Open Render Shell

1. Go to https://dashboard.render.com
2. Select your HostelOS service
3. Click the "Shell" tab (top right)

### 2. Create Test Gate Pass

Paste this Python script in the shell:

```python
python << 'SCRIPT_END'
from app import create_app
from app.extensions import db
from app.models.gate_pass import GatePass
from app.models.student import StudentProfile
from datetime import datetime, timedelta, timezone

app = create_app()
with app.app_context():
    # Get first student
    student = StudentProfile.query.first()
    
    if not student:
        print("ERROR: No students found!")
        exit(1)
    
    # Create test gate pass
    now = datetime.now(timezone.utc)
    gate_pass = GatePass(
        student_id=student.id,
        purpose="home_visit",
        destination="Mumbai, Maharashtra",
        departure_date=now + timedelta(days=1),
        expected_return_date=now + timedelta(days=3),
        emergency_contact="+91-9876543210",
        remarks="Test gate pass for workflow verification",
        status="pending"
    )
    
    db.session.add(gate_pass)
    db.session.commit()
    
    print(f"✓ Created gate pass #{gate_pass.id} for {student.user.full_name}")
    print(f"✓ Status: {gate_pass.status}")
    
    # Count pending
    pending = GatePass.query.filter_by(status="pending").count()
    print(f"✓ Total pending: {pending}")
SCRIPT_END
```

### 3. Verify in App

1. Open your Render app URL
2. Login as warden: `warden@hostelos.local` / `Warden123!`
3. Go to Gate Pass → Pending Requests
4. You should see the test gate pass!

## What This Does

- Creates a gate pass request for the first student in database
- Sets status to "pending" so warden can see it
- Sets realistic dates (tomorrow departure, +3 days return)
- Adds test data for all required fields

## Clean Up Test Data

To remove test gate passes later:

```python
python << 'SCRIPT_END'
from app import create_app
from app.extensions import db
from app.models.gate_pass import GatePass

app = create_app()
with app.app_context():
    # Delete all test gate passes
    test_passes = GatePass.query.filter(
        GatePass.remarks.like('%Test gate pass%')
    ).all()
    
    for gp in test_passes:
        db.session.delete(gp)
    
    db.session.commit()
    print(f"✓ Deleted {len(test_passes)} test gate passes")
SCRIPT_END
```

## Note

This is just for testing. The real fix is to deploy the updated form with calendar pickers so students can create their own requests properly.
