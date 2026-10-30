"""
Migration script to add otp_code column to gate_passes table
Run this once to update existing database
"""
from app import create_app
from app.extensions import db

app = create_app()

with app.app_context():
    print("\n=== ADDING OTP COLUMN TO GATE PASSES ===\n")
    
    try:
        # Add otp_code column
        with db.engine.connect() as conn:
            # Check if column already exists
            result = conn.execute(db.text("PRAGMA table_info(gate_passes)"))
            columns = [row[1] for row in result]
            
            if 'otp_code' in columns:
                print("✓ OTP column already exists!")
            else:
                print("Adding otp_code column...")
                conn.execute(db.text("ALTER TABLE gate_passes ADD COLUMN otp_code VARCHAR(6)"))
                conn.commit()
                print("✓ OTP column added successfully!")
            
            # Create index on otp_code
            try:
                conn.execute(db.text("CREATE UNIQUE INDEX IF NOT EXISTS ix_gate_passes_otp_code ON gate_passes(otp_code)"))
                conn.commit()
                print("✓ Index created on otp_code")
            except Exception as e:
                print(f"⚠ Index may already exist: {e}")
        
        # Generate OTP codes for existing approved gate passes that don't have one
        from app.models.gate_pass import GatePass
        
        approved_passes = GatePass.query.filter(
            GatePass.status.in_(['approved', 'active']),
            GatePass.otp_code.is_(None)
        ).all()
        
        if approved_passes:
            print(f"\nGenerating OTP codes for {len(approved_passes)} existing gate passes...")
            for gp in approved_passes:
                gp.generate_otp_code()
            db.session.commit()
            print(f"✓ Generated {len(approved_passes)} OTP codes")
        else:
            print("\n✓ All approved gate passes already have OTP codes")
        
        print("\n=== MIGRATION COMPLETE ===\n")
        
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
