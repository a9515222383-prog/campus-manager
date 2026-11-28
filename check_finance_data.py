"""Check finance module data and create test data if needed."""
from datetime import datetime, timedelta
from app import create_app
from app.extensions import db
from app.models import Hostel, StudentProfile, User, FeeStructure

app = create_app()

with app.app_context():
    # Check hostels
    hostels = Hostel.query.all()
    print(f"\n📍 Hostels: {len(hostels)} found")
    for h in hostels:
        print(f"  - {h.name} (ID: {h.id})")
    
    # Check students
    students = StudentProfile.query.count()
    print(f"\n👥 Students: {students} found")
    
    # Check fee structures
    fee_structures = FeeStructure.query.all()
    print(f"\n💰 Fee Structures: {len(fee_structures)} found")
    for fs in fee_structures:
        print(f"  - {fs.hostel.name} - {fs.room_type}: ₹{fs.monthly_rent/100}/month")
    
    # Create sample fee structure if none exist and hostels exist
    if not fee_structures and hostels:
        print("\n🔧 Creating sample fee structures...")
        for hostel in hostels[:2]:  # First 2 hostels
            for room_type in ['standard', 'deluxe']:
                fs = FeeStructure(
                    hostel_id=hostel.id,
                    room_type=room_type,
                    monthly_rent=500000 if room_type == 'standard' else 750000,  # ₹5000 or ₹7500
                    security_deposit=1000000,  # ₹10000
                    admission_fee=500000,  # ₹5000
                    maintenance_fee=100000,  # ₹1000
                    effective_from=datetime.utcnow()
                )
                db.session.add(fs)
        db.session.commit()
        print("  ✓ Sample fee structures created!")
    
    print("\n✅ Finance data check complete!")
