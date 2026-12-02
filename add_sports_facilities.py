"""Add sample sports facilities to the database."""
from app import create_app
from app.models import SportsFacility
from app.extensions import db
from datetime import time

def add_sample_facilities():
    """Create sample sports facilities."""
    app = create_app()
    
    with app.app_context():
        # Check if facilities already exist
        existing_count = SportsFacility.query.count()
        if existing_count > 0:
            print(f"⚠️  {existing_count} facilities already exist.")
            response = input("Do you want to add more facilities? (y/n): ")
            if response.lower() != 'y':
                print("Cancelled.")
                return
        
        facilities = [
            {
                "name": "Basketball Court 1",
                "facility_type": "outdoor",
                "sport_type": "Basketball",
                "capacity": 10,
                "description": "Full-size outdoor basketball court with floodlights for evening games.",
                "opens_at": time(6, 0),
                "closes_at": time(22, 0)
            },
            {
                "name": "Football Ground",
                "facility_type": "outdoor",
                "sport_type": "Football",
                "capacity": 22,
                "description": "Standard football field with goal posts and proper markings.",
                "opens_at": time(6, 0),
                "closes_at": time(20, 0)
            },
            {
                "name": "Badminton Court - Indoor",
                "facility_type": "indoor",
                "sport_type": "Badminton",
                "capacity": 4,
                "description": "Air-conditioned indoor badminton court with synthetic flooring.",
                "opens_at": time(6, 0),
                "closes_at": time(22, 0)
            },
            {
                "name": "Cricket Practice Nets",
                "facility_type": "outdoor",
                "sport_type": "Cricket",
                "capacity": 12,
                "description": "Four cricket practice nets with bowling machine facility.",
                "opens_at": time(6, 0),
                "closes_at": time(19, 0)
            },
            {
                "name": "Table Tennis Hall",
                "facility_type": "indoor",
                "sport_type": "Table Tennis",
                "capacity": 8,
                "description": "Indoor hall with 4 professional table tennis tables.",
                "opens_at": time(7, 0),
                "closes_at": time(22, 0)
            },
            {
                "name": "Volleyball Court",
                "facility_type": "outdoor",
                "sport_type": "Volleyball",
                "capacity": 12,
                "description": "Sand volleyball court with proper net and lighting.",
                "opens_at": time(6, 0),
                "closes_at": time(21, 0)
            },
            {
                "name": "Tennis Court 1",
                "facility_type": "outdoor",
                "sport_type": "Tennis",
                "capacity": 4,
                "description": "Hard court tennis facility with floodlights.",
                "opens_at": time(6, 0),
                "closes_at": time(22, 0)
            },
            {
                "name": "Gymnasium",
                "facility_type": "indoor",
                "sport_type": "Gym/Fitness",
                "capacity": 20,
                "description": "Fully equipped gymnasium with cardio and weight training equipment.",
                "opens_at": time(5, 30),
                "closes_at": time(22, 30)
            }
        ]
        
        added = 0
        for facility_data in facilities:
            # Check if facility already exists
            existing = SportsFacility.query.filter_by(name=facility_data["name"]).first()
            if existing:
                print(f"⏭️  Skipping '{facility_data['name']}' - already exists")
                continue
            
            facility = SportsFacility(
                name=facility_data["name"],
                facility_type=facility_data["facility_type"],
                sport_type=facility_data["sport_type"],
                capacity=facility_data["capacity"],
                description=facility_data["description"],
                opens_at=facility_data["opens_at"],
                closes_at=facility_data["closes_at"],
                is_active=True
            )
            db.session.add(facility)
            added += 1
            print(f"✅ Added: {facility_data['name']} ({facility_data['sport_type']})")
        
        db.session.commit()
        
        print(f"\n🎉 Successfully added {added} sports facilities!")
        print(f"📊 Total facilities in database: {SportsFacility.query.count()}")
        
        # Show all facilities
        print("\n📋 All Available Facilities:")
        all_facilities = SportsFacility.query.filter_by(is_active=True).all()
        for f in all_facilities:
            print(f"  • {f.name} ({f.sport_type}) - {f.facility_type.title()} - Capacity: {f.capacity}")

if __name__ == "__main__":
    add_sample_facilities()
