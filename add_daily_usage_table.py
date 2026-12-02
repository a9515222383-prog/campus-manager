"""Add MessDailyUsage table to database."""
from app import create_app
from app.extensions import db
from app.models import MessDailyUsage

def add_daily_usage_table():
    """Create the mess_daily_usage table."""
    app = create_app()
    
    with app.app_context():
        # Create the table
        db.create_all()
        print("✅ MessDailyUsage table created successfully!")
        print("📊 You can now track daily usage of inventory items.")

if __name__ == "__main__":
    add_daily_usage_table()
