# 📧 Email Configuration for Forgot Password Feature

## ✅ What's Already Done:

- ✅ Forgot password form created
- ✅ Password reset routes working
- ✅ Email template designed
- ✅ Token generation implemented
- ✅ Security measures in place

## 🔧 What You Need to Do:

Configure email server settings in Render.com to send password reset emails.

---

## 📮 Option 1: Gmail SMTP (Recommended for Testing)

### Step 1: Create Gmail App Password

1. **Go to your Gmail account**
2. **Enable 2-Step Verification:**
   - Google Account → Security → 2-Step Verification → Turn On
3. **Create App Password:**
   - Google Account → Security → App passwords
   - Select app: "Mail"
   - Select device: "Other" → Type "HostelOS"
   - Click **Generate**
   - Copy the 16-character password (e.g., `abcd efgh ijkl mnop`)

### Step 2: Add to Render.com

Go to Render Dashboard → Your Service → **Environment** tab:

```
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password-here
MAIL_DEFAULT_SENDER=HostelOS <your-email@gmail.com>
```

**Example:**
```
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=campusmanager2024@gmail.com
MAIL_PASSWORD=abcd efgh ijkl mnop
MAIL_DEFAULT_SENDER=Campus Manager <campusmanager2024@gmail.com>
```

---

## 📮 Option 2: SendGrid (Recommended for Production)

**Why SendGrid?**
- ✅ FREE tier: 100 emails/day
- ✅ Better deliverability
- ✅ No Gmail restrictions
- ✅ Email analytics

### Step 1: Create SendGrid Account

1. Go to https://sendgrid.com/
2. Sign up for FREE account
3. Verify your email
4. Go to **Settings** → **API Keys**
5. Click **Create API Key**
6. Name it "HostelOS"
7. Select **Full Access**
8. Copy the API key (starts with `SG.`)

### Step 2: Add to Render.com

```
MAIL_SERVER=smtp.sendgrid.net
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=apikey
MAIL_PASSWORD=SG.your-api-key-here
MAIL_DEFAULT_SENDER=HostelOS <noreply@yourdomain.com>
```

---

## 📮 Option 3: Outlook/Hotmail SMTP

```
MAIL_SERVER=smtp.office365.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@outlook.com
MAIL_PASSWORD=your-password
MAIL_DEFAULT_SENDER=HostelOS <your-email@outlook.com>
```

---

## 🎯 How to Add Environment Variables in Render:

### Method 1: Render Dashboard (Easiest)

1. Go to https://dashboard.render.com
2. Click on your **campus-manager** service
3. Click **"Environment"** tab on the left
4. Click **"Add Environment Variable"**
5. Add each variable one by one:
   - Key: `MAIL_SERVER`
   - Value: `smtp.gmail.com`
   - Click **Save Changes**
6. Repeat for all 6 variables above
7. Service will **auto-restart** with new settings

### Method 2: Update render.yaml (Advanced)

Add to `render.yaml` under `envVars:` section (but passwords should be in dashboard for security):

```yaml
- key: MAIL_SERVER
  value: smtp.gmail.com
- key: MAIL_PORT
  value: 587
- key: MAIL_USE_TLS
  value: true
```

---

## 🧪 How to Test:

### 1. After Adding Environment Variables:

1. Go to your live site: `https://your-app.onrender.com/auth/login`
2. Click **"Forgot Password?"** link
3. Enter a registered email (e.g., `admin@hostelos.com`)
4. Click **"Send Reset Link"**
5. Check the email inbox
6. Click the reset link
7. Enter new password
8. Login with new password

### 2. Expected Flow:

```
User clicks "Forgot Password"
  ↓
Enters email address
  ↓
System generates secure token
  ↓
Email sent with reset link
  ↓
User clicks link in email
  ↓
User enters new password
  ↓
Password updated in database
  ↓
User can login with new password
```

---

## 🔒 Security Features Already Built-In:

- ✅ **Token expires in 2 hours** (secure)
- ✅ **One-time use tokens** (can't reuse)
- ✅ **Email enumeration protection** (same message for valid/invalid emails)
- ✅ **Rate limiting** (5 requests per hour)
- ✅ **Strong password requirements** (uppercase, lowercase, digit, special char)

---

## 🚨 Common Issues & Solutions:

### Issue 1: "SMTPAuthenticationError"
**Solution:** 
- Gmail: Enable 2-Step Verification and create App Password
- Don't use regular Gmail password

### Issue 2: Email not received
**Check:**
- ✅ Spam/Junk folder
- ✅ Email address is correct
- ✅ MAIL_USERNAME matches sender email
- ✅ All environment variables saved

### Issue 3: "Connection refused"
**Solution:**
- Check MAIL_PORT is 587 (not 465)
- Ensure MAIL_USE_TLS is "true" (lowercase)

### Issue 4: "Sender address rejected"
**Solution:**
- MAIL_DEFAULT_SENDER must match MAIL_USERNAME
- Format: `Name <email@domain.com>`

---

## 📊 Current Configuration (config.py):

```python
# Already configured in your code:
MAIL_SERVER = os.environ.get("MAIL_SERVER", "localhost")
MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "True").lower() == "true"
MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", "HostelOS <noreply@hostelos.local>")
```

---

## 🎯 Quick Setup Checklist:

**Step 1:** Choose email provider (Gmail recommended)
- [ ] Create Gmail App Password OR
- [ ] Sign up for SendGrid

**Step 2:** Add to Render.com
- [ ] Go to Render Dashboard
- [ ] Click Environment tab
- [ ] Add MAIL_SERVER
- [ ] Add MAIL_PORT
- [ ] Add MAIL_USE_TLS
- [ ] Add MAIL_USERNAME
- [ ] Add MAIL_PASSWORD
- [ ] Add MAIL_DEFAULT_SENDER
- [ ] Save changes (service auto-restarts)

**Step 3:** Test
- [ ] Go to login page
- [ ] Click "Forgot Password"
- [ ] Enter email
- [ ] Check inbox
- [ ] Click reset link
- [ ] Set new password
- [ ] Login successful ✅

---

## 💡 Pro Tips:

1. **Use a dedicated email** for the system (e.g., `noreply@yourdomain.com`)
2. **Monitor email quota** (Gmail: 500/day, SendGrid free: 100/day)
3. **Keep App Password secure** (never commit to Git)
4. **Test with real email first** before sharing with users
5. **Customize email template** in `app/templates/auth/email/reset_password.html`

---

## 📧 Email Template Customization:

**Current template location:**
```
app/templates/auth/email/reset_password.html
```

**You can customize:**
- Logo/branding
- Colors
- Message text
- Footer information
- College name

---

## 🆘 Need Help?

**If emails still don't work:**

1. Check Render logs:
   - Dashboard → Logs tab
   - Look for "Failed to send reset email"

2. Test locally first:
   ```bash
   # Set environment variables in .env file
   MAIL_SERVER=smtp.gmail.com
   MAIL_PORT=587
   # ... etc
   
   # Run locally
   flask run
   ```

3. Share the error message with me and I'll fix it!

---

**Status:** ✅ Code ready, just needs email server configuration
**Time to setup:** 5-10 minutes
**Recommended:** Gmail SMTP (easiest for testing)
