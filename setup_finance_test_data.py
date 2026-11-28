"""Setup test data for finance module."""
from datetime import datetime
from app import create_app
from app.extensions import db
from app.models import Hostel, FeeStructure, Institution

app = create_app()

with app.app_context():
    print("\n🏢 Setting up Finance Test Data...")
    
    # First, ensure we have an institution
    institution = Institution.query.first()
    if not institution:
        print("\n🏛 Creating test institution...")
        institution = Institution(
            name="Test University",
            code="TU",
            address="123 University Road",
            city="Delhi",
            state="Delhi",
            pincode="110001",
            phone="+911234567890",
            email="admin@testuniversity.edu"
        )
        db.session.add(institution)
        db.session.commit()
        print("  ✓ Institution created")
    
    # Check if hostels exist
    existing_hostels = Hostel.query.all()
    
    if not existing_hostels:
        print("\n📍 Creating test hostels...")
        hostels_data = [
            {
                "institution_id": institution.id,
                "name": "Boys Hostel A",
                "code": "BHA",
                "gender": "male",
                "address": "Campus Road, University Area",
                "phone": "+919876543210",
                "total_capacity": 100
            },
            {
                "institution_id": institution.id,
                "name": "Girls Hostel A",
                "code": "GHA",
                "gender": "female",
                "address": "Garden Street, University Area",
                "phone": "+919876543211",
                "total_capacity": 120
            },
            {
                "institution_id": institution.id,
                "name": "Mixed Hostel",
                "code": "MH",
                "gender": "mixed",
                "address": "North Campus, University Area",
                "phone": "+919876543212",
                "total_capacity": 80
            }
        ]
        
        hostels = []
        for data in hostels_data:
            hostel = Hostel(**data)
            db.session.add(hostel)
            hostels.append(hostel)
        
        db.session.commit()
        print(f"  ✓ Created {len(hostels)} hostels")
    else:
        hostels = existing_hostels
        print(f"  ℹ Using existing {len(hostels)} hostels")
    
    # Create fee structures for each hostel
    print("\n💰 Creating fee structures...")
    
    fee_structures_created = 0
    for hostel in hostels:
        for room_type, rent in [('standard', 5000), ('deluxe', 7500), ('suite', 10000), ('shared', 3500)]:
            # Check if fee structure already exists
            existing = FeeStructure.query.filter_by(
                hostel_id=hostel.id,
                room_type=room_type,
                is_active=True
            ).first()
            
            if not existing:
                fs = FeeStructure(
                    hostel_id=hostel.id,
                    room_type=room_type,
                    monthly_rent=rent * 100,  # Convert to paise
                    security_deposit=10000 * 100,  # ₹10,000
                    admission_fee=5000 * 100,  # ₹5,000
                    maintenance_fee=1000 * 100,  # ₹1,000
                    effective_from=datetime.utcnow()
                )
                db.session.add(fs)
                fee_structures_created += 1
    
    db.session.commit()
    print(f"  ✓ Created {fee_structures_created} fee structures")
    
    # Summary
    print("\n" + "="*50)
    print("✅ Finance Test Data Setup Complete!")
    print("="*50)
    print(f"\n📊 Summary:")
    print(f"  • Hostels: {Hostel.query.count()}")
    print(f"  • Fee Structures: {FeeStructure.query.count()}")
    
    print(f"\n🔗 Access Finance Module:")
    print(f"  • Login as warden or admin")
    print(f"  • Navigate to: Finance > Fee Structures")
    print(f"  • URL: http://127.0.0.1:5000/finance/fee-structures")
    print()
