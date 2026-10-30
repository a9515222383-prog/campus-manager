# How to Scan QR Codes - Gate Pass System

## Overview

The gate pass system uses QR codes for secure entry/exit tracking. Security personnel scan these codes when students leave and return to the hostel.

---

## QR Code Generation

### When Does a QR Code Get Generated?

QR codes are **automatically generated** when a warden **approves** a gate pass request.

**Student Workflow:**
1. Student submits gate pass request → Status: **Pending** (No QR code yet)
2. Warden reviews and approves → Status: **Approved** + **QR code generated**
3. Student can now see the QR code

### QR Code Security

- **Format:** SHA-256 hash (64 characters)
- **Unique:** Each gate pass has a unique code
- **Secure:** Cannot be guessed or forged
- **Example:** `2412b09fbdbb153e6ef8a3c4d5f7e9a1b3c5d7e9f1a3b5c7d9e1f3a5b7c9d1e3f5`

---

## How Students See Their QR Code

### Step 1: View Approved Gate Pass

1. Login as student
2. Go to: **Gate Pass** → **My Gate Passes**
3. Click on an **Approved** gate pass
4. QR code appears on the right side

### What Students See:

```
┌─────────────────────────┐
│       QR Code           │
├─────────────────────────┤
│                         │
│    ████████████████     │
│    ██          ██       │
│    ██  ██████  ██       │
│    ██  ██████  ██       │
│    ██  ██████  ██       │
│    ██          ██       │
│    ████████████████     │
│                         │
├─────────────────────────┤
│ Scan this QR code       │
│ at the gate             │
└─────────────────────────┘
```

---

## How Security Scans QR Codes

Security personnel have **3 methods** to scan:

### Method 1: QR Scanner Device (Physical Scanner)

**Equipment:** USB/Bluetooth QR scanner (like barcode scanners used in stores)

**How it works:**
1. Login as security: `security@hostelos.local` / `Security123!`
2. Click: **Gate Pass** → **Scan QR**
3. Click in the input field
4. Point scanner at student's phone screen (QR code)
5. Scanner reads the QR code and types it into the field
6. Click **Exit** or **Entry** button

**Advantages:**
- ✅ Fast and convenient
- ✅ No typing needed
- ✅ Works like a barcode scanner

**Recommended Scanners:**
- 2D/QR scanners (can read from screens)
- Bluetooth wireless scanners
- USB wired scanners

### Method 2: Mobile Phone Camera (QR Reader App)

**Equipment:** Any smartphone with camera + QR reader app

**How it works:**
1. Security opens QR reader app on their phone
2. Student shows their gate pass QR code
3. Security scans it with their phone camera
4. QR app shows the 64-character code
5. Security logs into system on computer/tablet
6. Go to: **Gate Pass** → **Scan QR**
7. Copy-paste or type the code
8. Click **Exit** or **Entry** button

**Free QR Reader Apps:**
- iPhone: Built-in Camera app
- Android: Google Lens, QR Code Reader
- Both: QR Scanner apps from app store

### Method 3: Manual Entry (Text Input)

**Equipment:** Just keyboard/touchscreen

**How it works:**
1. Student shows their gate pass on phone
2. Student can see the QR code hash below the image
3. Security manually types or copies the code
4. Login as security on system
5. Go to: **Gate Pass** → **Scan QR**
6. Paste/type the 64-character code
7. Click **Exit** or **Entry** button

**Note:** This method is slower but works as a backup if scanners aren't available.

---

## Complete Scanning Workflow

### Scenario 1: Student Leaving Hostel (Exit)

1. **Student approaches gate:**
   - Opens gate pass on their phone
   - Shows QR code to security

2. **Security verifies:**
   - Checks student face matches profile
   - Opens scan page: **Gate Pass** → **Scan QR**

3. **Security scans:**
   - Scans QR code (using any method above)
   - Clicks **EXIT** button

4. **System records:**
   - ✅ Exit time recorded
   - ✅ Status changes: Approved → **Active**
   - ✅ Security guard name logged
   - ✅ Student can now leave

5. **Student receives confirmation:**
   - Success message shown
   - Exit time displayed
   - Expected return time shown

### Scenario 2: Student Returning to Hostel (Entry)

1. **Student approaches gate:**
   - Opens same gate pass on phone
   - Shows QR code to security

2. **Security verifies:**
   - Checks student face matches profile
   - Opens scan page: **Gate Pass** → **Scan QR**

3. **Security scans:**
   - Scans **same QR code** as exit
   - Clicks **ENTRY** button

4. **System records:**
   - ✅ Entry time recorded
   - ✅ Actual return date/time saved
   - ✅ Status changes: Active → **Completed**
   - ✅ Security guard name logged
   - ✅ Checks if overdue (warns if late)

5. **Student is back:**
   - Gate pass marked as completed
   - Full audit trail recorded

---

## Security Scanner Page Features

### URL
```
/gate-pass/scan
```

### What Security Sees:

```
┌──────────────────────────────────────────┐
│      Gate Security Scanner               │
│  Scan student QR codes for exit & entry  │
├──────────────────────────────────────────┤
│                                          │
│        🔲 QR Code Scan Icon              │
│                                          │
│  ┌────────────────────┬──────┬────────┐  │
│  │ Scan or enter QR   │ EXIT │ ENTRY │  │
│  └────────────────────┴──────┴────────┘  │
│                                          │
│   Scan the QR code or manually enter    │
│                                          │
├──────────────────────────────────────────┤
│  📤 Exit Scan       │  📥 Entry Scan     │
│  Student leaving    │  Student returning │
└──────────────────────────────────────────┘
```

### After Successful Scan:

```
┌──────────────────────────────────────────┐
│           ✅ Success!                     │
│                                          │
│  Student: Rahul Sharma                   │
│  Destination: Mumbai, Maharashtra        │
│  Expected Return: 02 Nov, 06:00 PM       │
│                                          │
│        [Scan Another]                    │
└──────────────────────────────────────────┘
```

### After Error:

```
┌──────────────────────────────────────────┐
│           ❌ Error                        │
│                                          │
│  Invalid QR code                         │
│  or                                      │
│  Exit already recorded                   │
│                                          │
│        [Scan Another]                    │
└──────────────────────────────────────────┘
```

---

## Testing the QR System

### Local Testing (http://localhost:5000)

**Step 1: Create & Approve Gate Pass**
```
1. Login: student1@example.com / Student123!
2. Gate Pass → Request New Pass
3. Fill form and submit
4. Logout

5. Login: warden@hostelos.local / Warden123!
6. Gate Pass → Pending Requests
7. Click Review → Approve
8. Note: QR code is now generated
9. Logout
```

**Step 2: View QR Code**
```
1. Login: student1@example.com / Student123!
2. Gate Pass → My Gate Passes
3. Click on approved pass
4. See QR code on right side
5. Copy the 64-character hash (below QR image)
```

**Step 3: Test Exit Scan**
```
1. Login: security@hostelos.local / Security123!
2. Gate Pass → Scan QR
3. Paste the 64-character hash
4. Click EXIT button
5. Should show: Success! Exit recorded
```

**Step 4: Test Entry Scan**
```
1. Same security login
2. Gate Pass → Scan QR
3. Paste same hash again
4. Click ENTRY button
5. Should show: Success! Entry recorded
```

---

## Recommended Setup for Real Deployment

### Option 1: Budget Setup (No Scanner)
**Cost:** $0

**Equipment:**
- Computer/tablet at gate
- Security uses mobile phone to read QR
- Copy-paste code into system

**Pros:** No cost  
**Cons:** Slower process

### Option 2: Basic Scanner Setup
**Cost:** $30-50

**Equipment:**
- 2D QR/Barcode scanner (USB)
- Computer at gate
- Plug-and-play, works like keyboard

**Recommended:** 
- NADAMOO 2D Wireless Scanner (~$35)
- Tera Wireless Barcode Scanner (~$40)

**Pros:** Fast, easy, reliable  
**Cons:** Small equipment cost

### Option 3: Tablet/Mobile Setup
**Cost:** $150-300 (if you need device)

**Equipment:**
- Tablet with camera (iPad/Android)
- Browser-based system
- Use built-in camera

**Pros:** Portable, modern  
**Cons:** Needs good lighting

---

## Troubleshooting

### QR Code Not Showing
**Problem:** Student approved but no QR visible  
**Solution:** 
- Check gate pass status is "Approved"
- Refresh the page
- Check if qr_code field has data in database

### "Invalid QR Code" Error
**Problem:** Scan fails with invalid code error  
**Causes:**
- Code copied incorrectly (must be exactly 64 chars)
- Code from different environment (local vs production)
- Code already used for entry (pass completed)

**Solution:**
- Check code length (must be 64 characters)
- No spaces before/after
- Case-sensitive (use exact match)

### "Exit Already Recorded" Error
**Problem:** Can't scan exit again  
**Solution:** This is correct! Each pass can only exit once. Need to scan entry instead.

### "No Exit Record Found" Error
**Problem:** Trying to scan entry without exit first  
**Solution:** Must scan EXIT first, then ENTRY later

---

## Security Best Practices

1. **Always verify student identity:**
   - Check ID card
   - Match face with profile photo
   - Don't rely only on QR code

2. **Check gate pass details:**
   - Verify destination makes sense
   - Check return time is reasonable
   - Note emergency contact

3. **Report suspicious activity:**
   - Multiple exit attempts
   - Overdue returns
   - Unusual patterns

4. **Keep scanner secure:**
   - Don't let students access scanner
   - Lock computer when away
   - Logout after each shift

---

## Admin Features

### View All Active Gate Passes
```
URL: /gate-pass/active
Shows: All students currently outside (exited but not returned)
Useful for: Emergency roll call, tracking
```

### View Overdue Passes
```
URL: /gate-pass/overdue
Shows: Students who didn't return on time
Useful for: Follow-up calls, alerts
```

---

## Questions?

**Q: Can students share QR codes?**  
A: Each QR is tied to a specific student. Security should verify ID.

**Q: What if student loses phone?**  
A: Warden can view the gate pass details and QR from admin panel.

**Q: Can we print QR codes?**  
A: Yes! Student can print the gate pass page with QR code.

**Q: Does QR code expire?**  
A: No, but it only works during the approved date range.

**Q: Can we scan with regular phone camera?**  
A: Yes! iPhone camera app and Android Google Lens can read QR codes.

---

## Next Steps

1. Deploy the fixes to Render (see PUSH_TO_GITHUB_NOW.md)
2. Test complete workflow on production
3. Consider purchasing a 2D QR scanner (~$35)
4. Train security staff on scanning procedure
5. Print this guide for security desk

---

**Ready to use!** Once deployed to Render, the QR system will work perfectly with any scanning method.
