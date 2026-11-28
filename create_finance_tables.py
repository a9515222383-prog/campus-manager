"""Create finance tables if they don't exist."""
from app import create_app
from app.extensions import db
from app.models import FeeStructure, Invoice, InvoiceLineItem, Payment

app = create_app()

with app.app_context():
    # Create tables
    db.create_all()
    print("✓ Finance tables created successfully!")
    
    # Check if tables exist
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    
    finance_tables = ['fee_structures', 'invoices', 'invoice_line_items', 'payments']
    
    print("\n📊 Finance Tables Status:")
    for table in finance_tables:
        if table in tables:
            print(f"  ✓ {table} exists")
        else:
            print(f"  ✗ {table} missing")
    
    print("\n✅ Finance module database setup complete!")
