#!/usr/bin/env python
"""Initialize database for production deployment."""

import os
import sys

def init_database():
    """Create all database tables."""
    try:
        from app import create_app
        from app.extensions import db
        
        # Create app with production config
        app = create_app('production')
        
        with app.app_context():
            print("Creating database tables...")
            db.create_all()
            print("✓ Database tables created successfully!")
            return True
            
    except Exception as e:
        print(f"✗ Error creating database tables: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)
