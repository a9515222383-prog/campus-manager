"""
Database initialization script for Vercel deployment
Run this locally to initialize your remote database
"""
import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app, db
from app.models import *

def init_database():
    """Initialize database tables"""
    print("🔧 Initializing database...")
    
    # Create app with production config
    app = create_app('production')
    
    with app.app_context():
        try:
            # Create all tables
            db.create_all()
            print("✅ Database tables created successfully!")
            
            # Verify tables were created
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"📊 Created {len(tables)} tables:")
            for table in tables:
                print(f"   - {table}")
                
        except Exception as e:
            print(f"❌ Error initializing database: {e}")
            raise

if __name__ == "__main__":
    print("=" * 60)
    print("Database Initialization Script")
    print("=" * 60)
    
    # Check if DATABASE_URL is set
    if not os.environ.get('DATABASE_URL'):
        print("❌ ERROR: DATABASE_URL environment variable not set!")
        print("Please set your database URL in .env file or environment")
        exit(1)
    
    db_url = os.environ.get('DATABASE_URL')
    # Mask password in output
    masked_url = db_url.split('@')[1] if '@' in db_url else 'unknown'
    print(f"📍 Database: ...@{masked_url}")
    print()
    
    init_database()
    
    print()
    print("=" * 60)
    print("✅ Initialization Complete!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Create admin user (see create_admin.py)")
    print("2. Deploy to Vercel")
    print("3. Test your application")
