# Gate Pass Scan - Error Troubleshooting

## Problem: "Network Error" on Scan Page

### Improved Error Handling

I've added better error handling that will now show the **actual error message** instead of just "Network error".

### What Changed:

1. **Backend:** Added detailed error messages for validation failures
2. **Frontend:** JavaScript now shows the actual error from server
3. **Console:** Errors logged to browser console (F12) for debugging

### How to Debug:

#### Step 1: Open Browser Console
1. Press **F12** on your keyboard
2. Click the **Console** tab
3. Try scanning again
4. Look for error messages in red

The console will now show:
- `Scan exit error: [actual error message]`
- `Scan entry error: [actual error message]`

#### Step 2: Check the Actual Error

Common errors and solutions:

**Error: "Validation error: qr_code: Field must be between 6 and 64 characters long"**
- **Cause:** Input is empty or wrong length
- **Solution:** Type exactly 6 digits (OTP) or 64 characters (QR code)

**Error: "Invalid QR code"**
- **Cause:** Code doesn't exist in database
- **Solution:** Make sure gate pass is approved and code is correct

**Error: "Gate pass is not approved"**
- **Cause:** Gate pass still pending
- **Solution:** Warden needs to approve it first

**Error: "Exit already recorded"**
- **Cause:** Student already did exit scan
- **Solution:** Use ENTRY button instead of EXIT

**Error: "No exit record found"**
- **Cause:** Trying to scan entry without exit first
- **Solution:** Must scan EXIT first, then ENTRY later

**Error: "CSRF token missing or invalid"**
- **Cause:** Security token expired or page cached
- **Solution:** Refresh the page (Ctrl+F5)

#### Step 3: Test Locally First

If production has errors, test locally:

```bash
# On your computer
python app.py

# Open browser to: http://localhost:5000
# Login as security: security@hostelos.local / Security123!
# Go to Gate Pass → Scan QR
# Test with OTP: 151736
```

If it works locally but not on Render, the issue is deployment-related.

### Common Deployment Issues:

#### Issue 1: Database Not Migrated

**Symptom:** "column otp_code not found"

**Solution:**
```bash
# In Render Shell:
python add_otp_column.py
```

#### Issue 2: No Approved Gate Passes

**Symptom:** "Invalid QR code" for all codes

**Solution:**
1. Create a gate pass as student
2. Approve it as warden
3. Then try scanning

#### Issue 3: Old Code Deployed

**Symptom:** OTP field doesn't exist, or form validation wrong

**Solution:**
1. Push latest code to GitHub
2. Wait for Render to redeploy
3. Check deployment logs

#### Issue 4: CSRF Token Issues

**Symptom:** "CSRF token missing"

**Solution:**
- Clear browser cache
- Hard refresh (Ctrl+F5)
- Try in incognito/private window

### Testing Procedure:

**Test the Complete Flow:**

1. **As Student:**
   ```
   Login: student1@example.com / Student123!
   - Go to Gate Pass → Request New Pass
   - Fill form with calendar dates
   - Submit
   - Note: Status should be "Pending"
   ```

2. **As Warden:**
   ```
   Login: warden@hostelos.local / Warden123!
   - Go to Gate Pass → Pending Requests
   - Should see the student's request
   - Click Review → Approve
   - Note the 6-digit OTP shown
   ```

3. **As Security:**
   ```
   Login: security@hostelos.local / Security123!
   - Go to Gate Pass → Scan QR
   - Type the 6-digit OTP (e.g., 151736)
   - Click EXIT
   - Should show: "Exit recorded successfully"
   ```

4. **As Security Again:**
   ```
   - Same scan page
   - Type same OTP: 151736
   - Click ENTRY
   - Should show: "Entry recorded successfully"
   ```

### Quick Fixes:

**If scan page shows "Network error":**

1. **Check browser console** (F12 → Console)
2. **Look for red error messages**
3. **Error will tell you exactly what's wrong**

**Common Quick Fixes:**

```
Error says: "Field must be between 6 and 64 characters"
→ Fix: Type exactly 6 digits for OTP

Error says: "Invalid QR code"
→ Fix: Make sure pass is approved and code is correct

Error says: "CSRF token"
→ Fix: Refresh page (Ctrl+F5)

Error says: "Gate pass is not approved"
→ Fix: Warden needs to approve first

Error says: "Permission denied"
→ Fix: Make sure logged in as security user
```

### Check Render Logs:

If still having issues:

1. Go to Render Dashboard
2. Click your service
3. Click "Logs" tab
4. Look for errors when you try to scan
5. Errors will show Python stack traces

Common log errors:
- `OperationalError: no such column: otp_code` → Run migration
- `AttributeError: 'GatePass' object has no attribute 'otp_code'` → Old code, redeploy
- `ValueError: Invalid QR code` → No matching gate pass in database

### Local vs Production Differences:

| Issue | Local | Production (Render) |
|-------|-------|---------------------|
| Database | SQLite (file) | PostgreSQL (server) |
| OTP column | Added ✅ | Need migration ⚠️ |
| Test data | Has data ✅ | Empty initially ⚠️ |
| Code version | Latest ✅ | Need push ⚠️ |

### What to Check on Render:

1. **Environment Variables:**
   - DATABASE_URL should be set
   - Not your GitHub token!

2. **Deployment Status:**
   - Should say "Deploy live"
   - Check time (should be recent)

3. **Build Logs:**
   - Should show no errors
   - Should complete successfully

4. **Database Migration:**
   - Run `add_otp_column.py` once
   - Verify no errors

### Still Not Working?

**Provide these details:**

1. What does browser console say? (F12 → Console)
2. What's in Render logs?
3. Is gate pass approved? (check as student)
4. What OTP/QR code are you trying?
5. Did you run migration?

### Next Steps:

1. **Push latest code** (includes error improvements)
2. **Deploy to Render**
3. **Try scanning again**
4. **Check console for actual error**
5. **Follow fix based on error message**

The improved error handling will make it much easier to identify and fix the exact issue!

---

## Summary of Improvements:

✅ Backend returns detailed validation errors  
✅ Frontend shows actual error messages  
✅ Console logging for debugging  
✅ Better exception handling  
✅ Clearer error messages for users  

**Now when you try to scan, you'll see the real problem instead of just "Network error"!**
