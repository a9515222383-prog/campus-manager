"""
Test script to verify the entry OTP feature works correctly
Run this after starting the Flask app
"""

def test_entry_otp_feature():
    """Manual test instructions for entry OTP feature"""
    
    print("=" * 60)
    print("ENTRY OTP FEATURE - MANUAL TEST GUIDE")
    print("=" * 60)
    
    print("\n📋 Prerequisites:")
    print("  1. Database migration completed (entry_otp_code column exists)")
    print("  2. Flask app running")
    print("  3. At least one student account with approved gate pass")
    
    print("\n🧪 Test Steps:")
    print("\n1️⃣  APPROVE GATE PASS")
    print("   - Login as admin/warden")
    print("   - Approve a pending gate pass")
    print("   ✓ Expected: Gate pass shows exit OTP (6 digits)")
    
    print("\n2️⃣  EXIT HOSTEL")
    print("   - Login as security")
    print("   - Go to scan page")
    print("   - Enter exit OTP from approved pass")
    print("   ✓ Expected: Exit recorded, status = 'active'")
    
    print("\n3️⃣  VIEW ACTIVE PASS AS STUDENT")
    print("   - Login as student (owner of gate pass)")
    print("   - Go to gate pass detail page")
    print("   ✓ Expected: See 'I'm at Gate' button (green, with key icon)")
    print("   ✓ Expected: See message about generating entry code")
    
    print("\n4️⃣  GENERATE ENTRY OTP")
    print("   - Click 'I'm at Gate' button")
    print("   - Wait for loading spinner")
    print("   ✓ Expected: Button replaced with entry OTP display")
    print("   ✓ Expected: Large 6-digit code displayed (different from exit OTP)")
    print("   ✓ Expected: Message 'Code sent to your phone'")
    
    print("\n5️⃣  VERIFY ENTRY OTP IN DATABASE")
    print("   - Check gate_passes table")
    print("   - Find the gate pass by ID")
    print("   ✓ Expected: entry_otp_code IS NOT NULL")
    print("   ✓ Expected: entry_otp_code != otp_code")
    
    print("\n6️⃣  TRY ENTRY WITH EXIT OTP (Should Fail)")
    print("   - Login as security")
    print("   - Try to scan entry using EXIT OTP")
    print("   ✓ Expected: Error 'Invalid entry code. Use your entry OTP.'")
    
    print("\n7️⃣  ENTRY WITH ENTRY OTP (Should Succeed)")
    print("   - Enter the ENTRY OTP at scan page")
    print("   ✓ Expected: Entry recorded successfully")
    print("   ✓ Expected: Status = 'completed'")
    print("   ✓ Expected: entry_otp_code set to NULL (invalidated)")
    
    print("\n8️⃣  TRY REUSE ENTRY OTP (Should Fail)")
    print("   - Try to use the same entry OTP again")
    print("   ✓ Expected: Error 'Invalid code' (already invalidated)")
    
    print("\n9️⃣  CHECK STUDENT DASHBOARD")
    print("   - View student gate pass list")
    print("   - For approved pass: Should show exit OTP (blue badge)")
    print("   - For active pass without entry OTP: Should show 'Get Entry Code' button")
    print("   - For active pass with entry OTP: Should show entry OTP (green badge)")
    
    print("\n✅ EXPECTED RESULTS SUMMARY:")
    print("   • Exit and entry use different OTPs")
    print("   • Entry OTP only generated on demand")
    print("   • Exit OTP cannot be used for entry")
    print("   • Entry OTP is one-time use")
    print("   • UI shows appropriate states (button vs OTP)")
    
    print("\n🔍 Database Queries for Verification:")
    print("   -- Check if column exists")
    print("   PRAGMA table_info(gate_passes);")
    print()
    print("   -- Check entry OTP values")
    print("   SELECT id, status, otp_code, entry_otp_code FROM gate_passes WHERE status='active';")
    print()
    print("   -- Verify uniqueness")
    print("   SELECT entry_otp_code, COUNT(*) FROM gate_passes GROUP BY entry_otp_code HAVING COUNT(*) > 1;")
    
    print("\n" + "=" * 60)
    print("Run these tests in your browser to verify the feature!")
    print("=" * 60)


if __name__ == "__main__":
    test_entry_otp_feature()
