"""
Database Migration Script: Add entry_otp_code column to gate_passes table

This script adds the entry_otp_code column to support two-OTP security system
where exit and entry use different OTP codes.

Run this script with: python add_entry_otp_column.py
"""

from app import create_app, db
from sqlalchemy import text

def main():
    app = create_app()
    
    with app.app_context():
        try:
            print("Starting migration: Adding entry_otp_code column...")
            
            # Check if column already exists
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('gate_passes')]
            
            if 'entry_otp_code' in columns:
                print("  - entry_otp_code column already exists, skipping...")
                return
            
            # Add column (SQLite doesn't support IF NOT EXISTS)
            print("  - Adding entry_otp_code column...")
            db.session.execute(text(
                "ALTER TABLE gate_passes ADD COLUMN entry_otp_code VARCHAR(6)"
            ))
            
            # Create unique index (which acts as unique constraint in SQLite)
            print("  - Adding unique index...")
            db.session.execute(text(
                "CREATE UNIQUE INDEX idx_gate_passes_entry_otp_unique ON gate_passes(entry_otp_code) WHERE entry_otp_code IS NOT NULL"
            ))
            
            db.session.commit()
            
            print("\n✓ Migration completed successfully!")
            print("  - entry_otp_code column added")
            print("  - Unique index created")
            print("\nExisting gate passes will have entry_otp_code = NULL")
            print("New entry OTPs will be generated when students click 'I'm at Gate'")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n✗ Migration failed: {e}")
            print("\nRollback instructions:")
            print("  To remove the changes, run:")
            print("    DROP INDEX IF EXISTS idx_gate_passes_entry_otp_unique;")
            print("    -- Note: SQLite doesn't support dropping columns easily")
            print("    -- You may need to recreate the table without this column")
            raise

if __name__ == "__main__":
    main()
