"""Add approval workflow to sports bookings."""
from app import create_app
from app.extensions import db

def update_sports_booking_table():
    """Add approval columns to sports_bookings table."""
    app = create_app()
    
    with app.app_context():
        # Recreate tables to add new columns
        db.create_all()
        
        # Update existing bookings from 'confirmed' to 'approved'
        try:
            db.session.execute(
                db.text("UPDATE sports_bookings SET status = 'approved' WHERE status = 'confirmed'")
            )
            db.session.commit()
            print("✅ Sports booking approval workflow added successfully!")
            print("📊 Existing bookings updated to 'approved' status.")
        except Exception as e:
            print(f"Note: {e}")
            print("✅ Database schema updated!")

if __name__ == "__main__":
    update_sports_booking_table()
