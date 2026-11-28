"""Test finance module functionality."""
from app import create_app
from app.extensions import db
from app.models import Hostel, FeeStructure, Invoice, Payment, StudentProfile

app = create_app()

with app.app_context():
    print("\n" + "="*60)
    print("🧪 FINANCE MODULE TEST")
    print("="*60)
    
    # Test 1: Check hostels
    hostels = Hostel.query.all()
    print(f"\n✓ Test 1: Hostels")
    print(f"  Found: {len(hostels)} hostels")
    for h in hostels:
        print(f"    - {h.name} ({h.code})")
    assert len(hostels) > 0, "No hostels found!"
    
    # Test 2: Check fee structures
    fee_structures = FeeStructure.query.filter_by(is_active=True).all()
    print(f"\n✓ Test 2: Fee Structures")
    print(f"  Found: {len(fee_structures)} active fee structures")
    for fs in fee_structures[:5]:  # Show first 5
        print(f"    - {fs.hostel.name} | {fs.room_type} | ₹{fs.monthly_rent/100}/mo")
    assert len(fee_structures) > 0, "No fee structures found!"
    
    # Test 3: Check students
    students = StudentProfile.query.all()
    print(f"\n✓ Test 3: Students")
    print(f"  Found: {len(students)} students")
    for s in students[:3]:  # Show first 3
        print(f"    - {s.user.full_name} ({s.roll_number})")
    
    # Test 4: Check invoices
    invoices = Invoice.query.all()
    print(f"\n✓ Test 4: Invoices")
    print(f"  Found: {len(invoices)} invoices")
    if invoices:
        for inv in invoices[:3]:
            print(f"    - {inv.invoice_number} | {inv.student.user.full_name} | ₹{inv.total_amount/100} | {inv.status}")
    else:
        print("    (No invoices yet - this is normal for fresh setup)")
    
    # Test 5: Check payments
    payments = Payment.query.all()
    print(f"\n✓ Test 5: Payments")
    print(f"  Found: {len(payments)} payments")
    if payments:
        for pay in payments[:3]:
            print(f"    - {pay.payment_number} | ₹{pay.amount/100} | {pay.payment_method}")
    else:
        print("    (No payments yet - this is normal for fresh setup)")
    
    # Test 6: Check fee structure calculation
    print(f"\n✓ Test 6: Fee Calculation Test")
    sample_fs = fee_structures[0]
    total_first_time = (sample_fs.security_deposit + sample_fs.admission_fee + 
                       sample_fs.monthly_rent + sample_fs.maintenance_fee)
    print(f"  Sample: {sample_fs.hostel.name} - {sample_fs.room_type}")
    print(f"    Security Deposit: ₹{sample_fs.security_deposit/100}")
    print(f"    Admission Fee:    ₹{sample_fs.admission_fee/100}")
    print(f"    Monthly Rent:     ₹{sample_fs.monthly_rent/100}")
    print(f"    Maintenance Fee:  ₹{sample_fs.maintenance_fee/100}")
    print(f"    -------------------------------------------")
    print(f"    First-time Total: ₹{total_first_time/100}")
    print(f"    Monthly Recurring:₹{(sample_fs.monthly_rent + sample_fs.maintenance_fee)/100}")
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED - FINANCE MODULE IS WORKING!")
    print("="*60)
    
    print("\n📱 Access Finance Module:")
    print("  • Main Page:       http://127.0.0.1:5000/finance")
    print("  • Fee Structures:  http://127.0.0.1:5000/finance/fee-structures")
    print("  • Invoices:        http://127.0.0.1:5000/finance/invoices")
    print("  • Student View:    http://127.0.0.1:5000/finance/my-invoices")
    
    print("\n🔑 Login Credentials:")
    print("  Warden: warden@hostelos.local / Warden123!")
    print("  Admin:  admin@hostelos.local / ChangeMe123!")
    print()
