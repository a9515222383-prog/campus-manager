# Demo Student Setup - SMS Testing

## Demo Student Credentials

### Student 1 (Main Demo - With Your Phone)
- **Email**: `student1@example.com`
- **Password**: `Student123!`
- **Name**: Rahul Sharma
- **Roll**: CS2021001
- **Parent Name**: Mr. Sharma
- **Parent Phone**: **9515222383** ⭐ (Your number!)

### Other Demo Students
- **Student 2**: `student2@example.com` / `Student123!` (Priya Patel)
- **Student 3**: `student3@example.com` / `Student123!` (Amit Kumar)

### Staff Accounts
- **Warden**: `warden@hostelos.local` / `Warden123!`
- **Security**: `security@hostelos.local` / `Security123!`
- **Admin**: `admin@hostelos.local` / `ChangeMe123!`

## SMS Testing Workflow

### Step 1: Login as Student
```
URL: http://localhost:5000/auth/login
Email: student1@example.com
Password: Student123!
```

### Step 2: Create Gate Pass
1. Navigate to: **Gate Pass → New Request**
2. Fill form:
   - Purpose: Personal
   - Destination: Home
   - Departure: Select date/time (calendar picker!)
   - Expected Return: Select date/time
   - Emergency Contact: 9515222383
3. Submit request

### Step 3: Approve as Warden
1. Logout (top right menu)
2. Login as warden:
   - Email: `warden@hostelos.local`
   - Password: `Warden123!`
3. Navigate to: **Gate Pass → Pending Requests**
4. Click **Review** on Rahul's request
5. Select **Approve** and add note
6. Submit → QR code and OTP generated

### Step 4: Exit Scan (Security)
1. Logout and login as security:
   - Email: `security@hostelos.local`
   - Password: `Security123!`
2. Navigate to: **Gate Pass → Scan**
3. Enter the 6-digit OTP (shown on approved gate pass)
4. Click **Record Exit**

**🔔 SMS SENT TO: +919515222383**
```
HostelOS Alert: Your ward Rahul Sharma has exited the hostel 
at 30-Oct-2026 02:30 PM. Destination: Home. 
This is an automated notification.
```

### Step 5: Entry Scan (Security)
1. Stay logged in as security
2. Go to: **Gate Pass → Scan**
3. Enter the same 6-digit OTP
4. Click **Record Entry**

**🔔 SMS SENT TO: +919515222383**
```
HostelOS Alert: Your ward Rahul Sharma has returned safely 
to the hostel at 30-Oct-2026 06:45 PM. 
This is an automated notification.
```

## What You'll See

### Without Twilio Credentials (Current State)
**In Console/Logs:**
```
📱 SMS Preview (not sent - credentials not configured):
   To: +919515222383
   Message: HostelOS Alert: Your ward Rahul Sharma has exited...
```

**On Screen:**
- ✅ Exit recorded successfully
- ✅ Entry recorded successfully
- ✅ Gate pass completed

**In Logs:**
- ℹ️ SMS messages logged
- ℹ️ "SMS Preview (not sent)"

### With Twilio Credentials (Production)
**On Your Phone (9515222383):**
- 📱 SMS received on exit
- 📱 SMS received on entry

**In Console:**
```
INFO: SMS sent via Twilio. SID: SM...
INFO: Exit SMS sent for gate pass 123
INFO: Entry SMS sent for gate pass 123
```

## Enabling Real SMS

### Option 1: For Testing on Your Local Machine
1. Sign up for Twilio: https://www.twilio.com/try-twilio
2. Get credentials from console.twilio.com
3. Update `.env` file:
   ```
   SMS_ENABLED=true
   TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
   TWILIO_AUTH_TOKEN=your_token
   TWILIO_PHONE_NUMBER=+1234567890
   ```
4. Restart Flask: `python app.py`
5. Test workflow again
6. **Real SMS sent to 9515222383!** 📱

### Option 2: For Production (Render)
1. Get Twilio credentials
2. Go to Render Dashboard → Environment
3. Add variables:
   ```
   TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
   TWILIO_AUTH_TOKEN=your_token
   TWILIO_PHONE_NUMBER=+1234567890
   ```
4. Service auto-restarts
5. Test on production URL
6. **Real SMS sent to 9515222383!** 📱

## Twilio Free Trial

### What You Get
- $15 free credit
- ≈500 SMS to India
- Test with verified numbers only
- Upgrade anytime for unrestricted sending

### Verified Numbers (Trial Account)
Trial accounts can only send to verified numbers:
1. Go to console.twilio.com
2. Phone Numbers → Verified Caller IDs
3. Add: +919515222383
4. Enter verification code sent to phone
5. Now SMS will work!

### Full Account (No Restrictions)
- Upgrade to paid account
- Send to any number
- No verification needed
- Pay per use (≈₹0.40 per SMS)

## Quick Test Commands

### Check Student Phone
```bash
python -c "
from app import create_app
from app.models.user import User

app = create_app()
with app.app_context():
    student = User.query.filter_by(email='student1@example.com').first()
    print(f'Student: {student.name}')
    print(f'Parent Phone: {student.student_profile.parent_phone}')
"
```

### Test SMS Service
```bash
python test_sms_feature.py
```

### Update Parent Phone (If Needed)
```bash
python update_demo_student_phone.py
```

## Troubleshooting

### Phone Number Not Set
Run update script:
```bash
python update_demo_student_phone.py
```

### SMS Not Logging
Check `.env`:
```bash
SMS_ENABLED=true
```

### Wrong Phone Number
Update manually:
1. Login as admin
2. Go to Students → Rahul Sharma
3. Edit Profile → Parent Phone: 9515222383
4. Save

## Complete Test Checklist

- [ ] Student1 parent phone set to 9515222383
- [ ] Login as student1
- [ ] Create gate pass (calendar picker works!)
- [ ] Login as warden and approve
- [ ] Login as security
- [ ] Scan exit → Check logs for SMS preview
- [ ] Scan entry → Check logs for SMS preview
- [ ] Both SMS show phone: +919515222383
- [ ] Messages look correct

## Next Steps

1. **Test Locally Without SMS** ✅
   - Complete workflow works
   - SMS messages logged
   - Your phone number configured

2. **Deploy to Production** 
   - Push code to GitHub
   - Render auto-deploys
   - Test workflow on production

3. **Enable Real SMS** (Optional)
   - Get Twilio account
   - Add credentials
   - Receive real SMS on 9515222383!

---

## Demo Ready! 🎉

Your phone number (9515222383) is now configured for the demo student.

Test the complete gate pass workflow and see SMS notifications in the logs!

When you're ready, add Twilio credentials and receive real SMS on your phone! 📱
