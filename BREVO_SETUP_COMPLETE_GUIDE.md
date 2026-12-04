# 📧 Brevo Free Setup - Complete Step-by-Step Guide

## ✅ Why Brevo Free is Good:

- ✅ **300 emails per day** (9,000 per month)
- ✅ **Completely FREE forever**
- ✅ No credit card required
- ✅ Easy 5-minute setup
- ✅ Professional email delivery
- ✅ Email tracking and analytics
- ✅ Can upgrade later if needed

---

## 🚀 Step-by-Step Setup (5 Minutes)

### **Step 1: Create Brevo Account (2 minutes)**

1. **Go to:** https://www.brevo.com/
2. **Click:** "Sign up free" (top right)
3. **Fill in:**
   - Email: your-email@gmail.com
   - Password: (create strong password)
   - Company name: Your College Name
4. **Click:** "Create my account"
5. **Check your email** and click verification link
6. **Complete profile:**
   - First name, Last name
   - Phone number (optional)
   - Country, Time zone
7. **Click:** "Continue"

✅ **Account created!**

---

### **Step 2: Get SMTP Credentials (2 minutes)**

After logging in to Brevo dashboard:

1. **Click your name** (top right corner)
2. **Click:** "SMTP & API"
3. **Scroll down** to "SMTP" section
4. **You'll see:**
   ```
   Server: smtp-relay.brevo.com
   Port: 587
   Login: your-email@gmail.com
   ```
5. **Click:** "Generate a new SMTP key"
6. **Give it a name:** "HostelOS Production"
7. **Click:** "Generate"
8. **Copy the SMTP key** (looks like: `xsmtpsib-a1b2c3d4...`)
   
   ⚠️ **IMPORTANT:** Copy this now! You can't see it again.

✅ **SMTP credentials ready!**

---

### **Step 3: Verify Sender Email (1 minute)**

**Important:** Brevo requires you to verify the email address you'll send from.

1. Still in Brevo dashboard
2. **Click:** "Senders & IP" (left menu) → "Senders"
3. **Click:** "Add a new sender"
4. **Fill in:**
   - Sender name: Hostel Management System
   - Sender email: your-email@gmail.com (use the same email)
5. **Click:** "Add"
6. **Check your email** (your-email@gmail.com)
7. **Click verification link** in email from Brevo

✅ **Sender verified!**

---

### **Step 4: Add to Render.com (3 minutes)**

Now add these credentials to your live site:

1. **Go to:** https://dashboard.render.com
2. **Click** your service: **"campus-manager"**
3. **Click:** "Environment" (left sidebar)
4. **Click:** "Add Environment Variable"

**Add these 6 variables one by one:**

#### Variable 1:
```
Key: MAIL_SERVER
Value: smtp-relay.brevo.com
```
Click "Add" or "Save"

#### Variable 2:
```
Key: MAIL_PORT
Value: 587
```

#### Variable 3:
```
Key: MAIL_USE_TLS
Value: true
```

#### Variable 4:
```
Key: MAIL_USERNAME
Value: your-email@gmail.com
```
(Use the SAME email you signed up with)

#### Variable 5:
```
Key: MAIL_PASSWORD
Value: xsmtpsib-a1b2c3d4e5f6...
```
(Paste the SMTP key you copied from Brevo)

#### Variable 6:
```
Key: MAIL_DEFAULT_SENDER
Value: Hostel Management System <your-email@gmail.com>
```
(Format exactly like this: Name <email>)

5. **Click:** "Save Changes"

✅ **Service will restart automatically (takes 1 minute)**

---

## 🧪 Test It Right Now!

### **Step 1: Create a Test User**

1. Go to your live site
2. If you haven't created admin user yet, use the default:
   - Email: `admin@hostelos.com`
   - Password: `admin123`

### **Step 2: Test Password Reset**

1. **Logout** (if logged in)
2. **Go to login page:** `https://your-site.onrender.com/auth/login`
3. **Click:** "Forgot Password?" link
4. **Enter email:** `admin@hostelos.com` (or any registered email)
5. **Click:** "Send Reset Link"
6. **You'll see:** "If that email is registered, you will receive a reset link shortly."

### **Step 3: Check Email**

1. **Go to:** The email inbox of the user you tested (e.g., admin@hostelos.com)
2. **Wait 1-2 minutes** (usually instant)
3. **Check spam folder** if not in inbox
4. **You should receive:**
   - Subject: "HostelOS — Password Reset Request"
   - From: Hostel Management System
   - Blue button: "Reset Password"

### **Step 4: Reset Password**

1. **Click** the "Reset Password" button in email
2. **Enter new password** (must be strong: uppercase, lowercase, number, special char)
3. **Confirm password**
4. **Click:** "Reset Password"
5. **You'll see:** "Password reset successfully"
6. **Login** with new password

✅ **If this works, your email is configured perfectly!**

---

## 📊 Monitor Your Usage

### **Check Email Statistics:**

1. **Brevo Dashboard:** https://app.brevo.com
2. **Click:** "Statistics" (left menu)
3. **You'll see:**
   - Emails sent today
   - Delivery rate
   - Open rate
   - Click rate
   - Remaining quota (300/day)

### **Daily Quota:**

```
Free Plan Limits:
- 300 emails per day
- 9,000 emails per month
- Resets at midnight UTC
```

**Example Usage:**
- Password resets: 10-20 per day
- Notifications: 50-100 per day
- Monthly bills: 1,500 (spread over month = 50/day)
- Announcements: Occasional

**Total:** Usually well under 300/day for password resets

---

## 🎨 Customize Email Template (Optional)

**Location:** `app/templates/auth/email/reset_password.html`

**You can change:**
- Logo (add college logo)
- Colors (match college branding)
- Text message
- Footer information

**Example customization:**

```html
<h2 style="color:#0d6efd;">Your College Name - Password Reset</h2>
<img src="https://yourcollege.edu/logo.png" style="width:150px;"/>
<p>You requested a password reset for your hostel account.</p>
```

**After editing:**
```bash
git add app/templates/auth/email/reset_password.html
git commit -m "Customize email template with college branding"
git push origin main
```

Render will auto-deploy in 2-3 minutes.

---

## 🚨 Troubleshooting

### **Issue 1: "SMTP Authentication Error"**

**Solution:**
- ✅ Check MAIL_USERNAME is exactly the email you signed up with
- ✅ Check MAIL_PASSWORD is the SMTP key (not your Brevo login password)
- ✅ Regenerate SMTP key in Brevo if needed

### **Issue 2: "Email not received"**

**Check:**
- ✅ Spam/Junk folder
- ✅ Email address is registered in your system
- ✅ Sender email is verified in Brevo
- ✅ Check Brevo dashboard for delivery status

**Debug:**
1. Go to Brevo Dashboard → Logs
2. Check if email was sent
3. Check delivery status

### **Issue 3: "Sender address not verified"**

**Solution:**
1. Brevo Dashboard → Senders & IP
2. Check if sender email has green checkmark
3. If not, verify it
4. MAIL_DEFAULT_SENDER must match verified sender

### **Issue 4: "Daily quota exceeded"**

**You'll see this if you send more than 300 emails/day**

**Solutions:**
- Wait for quota reset (midnight UTC)
- Upgrade to paid plan ($25/month = 20,000 emails)
- Use batch processing (send emails in smaller groups)

---

## 📈 When to Upgrade

### **Upgrade to Brevo Starter ($25/month) if:**

- ✅ Sending more than 300 emails/day regularly
- ✅ Need more than 9,000 emails/month
- ✅ Want to remove Brevo branding
- ✅ Need advanced features (A/B testing, automation)

### **Cost Comparison:**

| Plan | Cost | Emails/Month | Emails/Day |
|------|------|--------------|------------|
| Free | $0 | 9,000 | 300 |
| Starter | $25 | 20,000 | ~666 |
| Business | $65 | 100,000 | ~3,333 |

---

## ✅ Your Complete Configuration

**Add these to Render Environment:**

```
MAIL_SERVER=smtp-relay.brevo.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=xsmtpsib-your-smtp-key-here
MAIL_DEFAULT_SENDER=Hostel Management System <your-email@gmail.com>
```

---

## 🎯 Checklist

**Setup:**
- [ ] Sign up for Brevo account
- [ ] Verify email address
- [ ] Generate SMTP key
- [ ] Verify sender email
- [ ] Add 6 environment variables to Render
- [ ] Save changes (service restarts)

**Testing:**
- [ ] Go to login page
- [ ] Click "Forgot Password"
- [ ] Enter registered email
- [ ] Check inbox (and spam)
- [ ] Click reset link
- [ ] Set new password
- [ ] Login successful ✅

**Monitoring:**
- [ ] Bookmark Brevo dashboard
- [ ] Check daily email quota
- [ ] Monitor delivery rate
- [ ] Plan upgrade if needed

---

## 💡 Pro Tips

### **1. Daily Quota Management:**

If you approach 300 emails/day:

**Option A:** Prioritize critical emails
- Password resets: High priority
- Bill notifications: Medium priority
- Announcements: Low priority (batch monthly)

**Option B:** Upgrade to Starter ($25/month)

**Option C:** Use SMS for some notifications

### **2. Email Best Practices:**

✅ **Keep subject lines clear**
- Current: "HostelOS — Password Reset Request"
- Good: "Your College Name - Password Reset"

✅ **Add unsubscribe link** (for non-critical emails)

✅ **Monitor bounce rates** in Brevo dashboard

✅ **Use plain text version** (Brevo auto-generates this)

### **3. Deliverability Tips:**

✅ **Use verified sender** (required)
✅ **Avoid spam words** (FREE, URGENT, CLICK NOW)
✅ **Professional formatting**
✅ **Valid reply-to address**

---

## 📞 Support

**Brevo Support:**
- Help Center: https://help.brevo.com/
- Email: support@brevo.com
- Chat: Available in dashboard

**Common Issues:**
- SMTP not working → Check credentials
- Email not delivered → Check spam, verify sender
- Quota exceeded → Upgrade or wait for reset

**Need Help?**
Share the error message and I'll help you fix it!

---

## 🎉 You're All Set!

**Your email system is now:**
- ✅ Configured with Brevo
- ✅ 300 emails per day (9,000/month)
- ✅ Professional delivery
- ✅ Free forever
- ✅ Ready for password resets
- ✅ Scalable (can upgrade anytime)

**Next Steps:**
1. Complete the setup above
2. Test password reset feature
3. Monitor usage in Brevo dashboard
4. Upgrade if you need more emails

**Estimated Setup Time:** 10 minutes total
**Current Status:** Ready to configure!

---

**Let me know when you've completed the setup and I'll help you test it! 🚀**
