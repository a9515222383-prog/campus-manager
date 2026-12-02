"""Migrate sports_bookings table to add approval columns."""
import sqlite3
import shutil
from datetime import datetime
from pathlib import Path

def backup_database():
    """Create a backup of the database."""
    db_path = Path("instance/hostelOS.db")
    if db_path.exists():
        backup_path = Path(f"instance/hostelOS_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
        shutil.copy(db_path, backup_path)
        print(f"✅ Database backed up to: {backup_path}")
        return True
    return False

def migrate_sports_bookings():
    """Add approval columns to sports_bookings table."""
    
    # Backup first
    if not backup_database():
        print("⚠️  Database not found. Creating new one...")
    
    # Connect to database
    conn = sqlite3.connect('instance/hostelOS.db')
    cursor = conn.cursor()
    
    try:
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(sports_bookings)")
        columns = [col[1] for col in cursor.fetchall()]
        
        columns_to_add = []
        if 'approved_by' not in columns:
            columns_to_add.append(('approved_by', 'INTEGER'))
        if 'approved_at' not in columns:
            columns_to_add.append(('approved_at', 'TIMESTAMP'))
        if 'rejection_reason' not in columns:
            columns_to_add.append(('rejection_reason', 'TEXT'))
        
        if not columns_to_add:
            print("✅ All columns already exist!")
            return
        
        # Add new columns
        for col_name, col_type in columns_to_add:
            sql = f"ALTER TABLE sports_bookings ADD COLUMN {col_name} {col_type}"
            cursor.execute(sql)
            print(f"✅ Added column: {col_name} ({col_type})")
        
        # Update existing bookings from 'confirmed' to 'approved'
        cursor.execute("UPDATE sports_bookings SET status = 'approved' WHERE status = 'confirmed'")
        updated = cursor.rowcount
        print(f"✅ Updated {updated} bookings from 'confirmed' to 'approved'")
        
        # Commit changes
        conn.commit()
        print("\n🎉 Migration completed successfully!")
        
        # Verify
        cursor.execute("PRAGMA table_info(sports_bookings)")
        all_columns = [col[1] for col in cursor.fetchall()]
        print(f"\n📋 Current columns in sports_bookings table:")
        for col in all_columns:
            print(f"  • {col}")
        
    except sqlite3.Error as e:
        print(f"❌ Error during migration: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    print("🔄 Starting sports_bookings table migration...")
    print("=" * 60)
    migrate_sports_bookings()
    print("=" * 60)
    print("✅ Migration process completed!")
