# Deployment Checklist - Calendar Fix & SMS Notifications

## ✅ Changes Made

### 1. Calendar Picker Fix
- [x] Fixed base.html template blocks
- [x] Calendar now opens on gate pass form
- [x] Date pickers work properly

### 2. SMS Parent Notifications
- [x] Created SMS service (`app/services/sms_service.py`)
- [x] Integrated with gate pass exit/entry
- [x] Added configuration to config.py
- [x] Updated .env.example
- [x] Created comprehensive setup guide

## 📋 Pre-Deployment Tasks

### Code Ready
- [ ] Review changes: `git status`
- [ ] Test calendar picker locally
- [ ] Test SMS service (even if disabled)
- [ ] Verify no syntax errors: `python -m py_compile app/gate_pass/services.py`

### Install Dependencies
```bash
pip install twilio
pip freeze > requirements.txt
```

### Update Git
```bash
git add .
git commit -m "Fix calendar picker and add SMS parent notifications"
git push origin main
```

## 🚀 Deployment Steps

### Step 1: Push to GitHub
```bash
# Check what will be committed
git status

# Add all changes
git add .

# Commit with clear message
git commit -m "Add calendar picker fix and SMS parent notifications

- Fix: Calendar picker blocks in base template
- Feature: SMS notifications on gate pass exit/entry
- Add: Twilio/AWS SNS integration
- Add: SMS setup guide and documentation"

# Push to GitHub
git push origin main
```

### Step 2: Configure Render Environment (Optional for SMS)

**If you want SMS enabled on production:**

1. Go to Render Dashboard
2. Select your web service
3. Click **Environment** tab
4. Add these variables:

```
SMS_ENABLED=true
SMS_PROVIDER=twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_token_here
TWILIO_PHONE_NUMBER=+1234567890
```

5. Click **Save Changes**

**If you want to test without SMS first:**
- Set `SMS_ENABLED=false` or don't add SMS variables
- SMS will be logged but not sent

### Step 3: Wait for Auto-Deploy
- Render automatically deploys on git push
- Watch deploy logs: Render Dashboard → Logs
- Deployment takes 2-3 minutes

### Step 4: Verify Deployment

**Check Calendar:**
1. Login to production site
2. Go to Gate Pass → New Request
3. Click on departure date field
4. ✅ Calendar should open

**Check SMS Service:**
1. View Render logs
2. Look for: `"Twilio SMS service initialized"` or `"SMS disabled"`
3. No errors on startup

## 🧪 Testing on Production

### Test 1: Calendar Picker
1. Login as student
2. Navigate to Gate Pass → New Request
3. Click departure date field → Calendar opens ✅
4. Click return date field → Calendar opens ✅
5. Select dates and submit form → Success ✅

### Test 2: SMS Notifications (if enabled)

**Prerequisites:**
- Student has parent phone in profile
- SMS_ENABLED=true on Render
- Twilio credentials configured

**Test Steps:**
1. Login as student → Create gate pass request
2. Login as warden → Approve gate pass
3. Login as security → Scan exit (use OTP or QR)
   - ✅ Parent receives exit SMS
   - Check phone: "Your ward [Name] has exited..."
4. Scan entry (use same OTP or QR)
   - ✅ Parent receives entry SMS
   - Check phone: "Your ward [Name] has returned safely..."

**If SMS disabled:**
- Check Render logs for: `"SMS disabled. Would send to..."`
- Logs show what would be sent

## 📊 Monitoring

### Check Render Logs
```
Render Dashboard → Your Service → Logs
```

**Look for:**
- ✅ `"Twilio SMS service initialized"` (if enabled)
- ✅ `"SMS sent via Twilio. SID: SM..."` (on exit/entry)
- ⚠️ `"Failed to send SMS..."` (check credentials)

### Check Twilio Console (if enabled)
1. Go to [console.twilio.com](https://console.twilio.com)
2. Check **Messaging** → **Logs**
3. Verify SMS are being sent
4. Check delivery status

## 🐛 Troubleshooting

### Calendar Not Opening
**Symptoms:** Click date field, nothing happens

**Solutions:**
1. Hard refresh: Ctrl+Shift+R (or Cmd+Shift+R)
2. Clear browser cache
3. Check browser console (F12) for errors
4. Verify Flatpickr CSS/JS loading in page source

### SMS Not Sending
**Symptoms:** No SMS received, logs show errors

**Check:**
1. Is SMS enabled? `SMS_ENABLED=true`
2. Credentials correct? Check Render environment
3. Parent phone in profile? Check student profile
4. Twilio account active? Check console.twilio.com
5. Trial account? Verify parent number in Twilio

### "Twilio library not installed"
**Solution:**
```bash
pip install twilio
pip freeze > requirements.txt
git add requirements.txt
git commit -m "Add twilio to requirements"
git push
```

## 💰 Cost Management

### SMS Costs (if enabled)
- India: ~₹0.40 per SMS
- Each gate pass = 2 SMS (exit + entry)
- Monitor usage in Twilio Console

### Cost Control Tips
1. Start with `SMS_ENABLED=false` to test
2. Enable for specific hostels only
3. Add opt-in/opt-out feature
4. Use free trial credit first ($15 = ~500 SMS)

## 📝 Post-Deployment Checklist

- [ ] Calendar opens on gate pass form ✅
- [ ] SMS service initialized (check logs) ✅
- [ ] Create test gate pass ✅
- [ ] Approve gate pass ✅
- [ ] Test exit scan ✅
- [ ] Test entry scan ✅
- [ ] Verify SMS received (if enabled) ✅
- [ ] Check Render logs for errors ✅
- [ ] Check Twilio logs (if SMS enabled) ✅
- [ ] Update team on new features ✅

## 📚 Documentation

**For Users:**
- `SMS_SETUP_GUIDE.md` - Complete SMS setup instructions
- `RECENT_CHANGES.md` - Quick overview of changes

**For Developers:**
- `app/services/sms_service.py` - SMS service code
- `app/gate_pass/services.py` - Gate pass logic with SMS
- `.env.example` - Configuration examples

## 🎯 Success Criteria

✅ **Calendar Fix:**
- Students can select dates using calendar picker
- Both departure and return dates work
- Form validation works correctly

✅ **SMS Notifications (if enabled):**
- Parents receive SMS on exit
- Parents receive SMS on entry
- SMS includes correct information
- No system errors

## 🔄 Rollback Plan

If something goes wrong:

```bash
# Find previous working commit
git log --oneline

# Rollback to previous version
git revert HEAD

# Or reset to specific commit
git reset --hard <commit-hash>
git push --force origin main
```

Render will auto-deploy the rollback.

---

## Ready to Deploy? ✈️

```bash
# One command deploy:
git add . && git commit -m "Fix calendar and add SMS" && git push origin main
```

Then wait 2-3 minutes for Render to deploy!

**See:** `RECENT_CHANGES.md` for feature details  
**See:** `SMS_SETUP_GUIDE.md` for SMS configuration
