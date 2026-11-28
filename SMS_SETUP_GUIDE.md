# SMS Parent Notification Setup Guide

## Overview

The hostel management system now sends SMS notifications to parents when their ward exits or enters the hostel. This feature helps keep parents informed about their child's movements.

## Notification Events

### 1. Exit Notification
When a student exits the hostel:
```
HostelOS Alert: Your ward [Student Name] has exited the hostel 
at [Time]. Destination: [Destination]. 
This is an automated notification.
```

### 2. Entry Notification (On-Time)
When a student returns on time:
```
HostelOS Alert: Your ward [Student Name] has returned safely 
to the hostel at [Time]. 
This is an automated notification.
```

### 3. Entry Notification (Late)
When a student returns late:
```
HostelOS Alert: Your ward [Student Name] has returned late 
to the hostel at [Time]. 
This is an automated notification.
```

## Prerequisites

### Parent Phone Number Required
- Students must have their parent's phone number saved in their profile
- Navigate to: **Profile → Edit Profile → Parent Phone**
- Format: 10-digit mobile number (e.g., 9876543210)
- System automatically adds +91 country code for Indian numbers

## Setup Instructions

### Option 1: Twilio (Recommended for Production)

#### Step 1: Create Twilio Account
1. Go to [https://www.twilio.com/try-twilio](https://www.twilio.com/try-twilio)
2. Sign up for a free trial account
3. Get $15 free credit (good for ~500 SMS in India)

#### Step 2: Get Twilio Credentials
1. Go to Twilio Console Dashboard
2. Copy these values:
   - **Account SID** (starts with AC...)
   - **Auth Token** (click to reveal)
3. Get a phone number:
   - Go to Phone Numbers → Manage → Buy a number
   - Choose a number with SMS capability
   - For India, get an Indian number or use Alphanumeric Sender ID

#### Step 3: Configure Environment Variables
Add to your `.env` file or Render environment:

```bash
SMS_ENABLED=true
SMS_PROVIDER=twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+12345678900
```

#### Step 4: Install Twilio Library
```bash
pip install twilio
pip freeze > requirements.txt
```

#### Pricing (India)
- India SMS: ~₹0.30-0.50 per message
- 1000 SMS ≈ ₹300-500/month
- Free trial: $15 credit (~500 SMS)

### Option 2: AWS SNS (For AWS Users)

#### Step 1: AWS Account Setup
1. Log in to AWS Console
2. Go to SNS (Simple Notification Service)
3. Enable SMS in your preferred region

#### Step 2: Get AWS Credentials
1. Go to IAM → Users → Create User
2. Grant **AmazonSNSFullAccess** permission
3. Create access key
4. Copy:
   - AWS Access Key ID
   - AWS Secret Access Key

#### Step 3: Configure Environment Variables
```bash
SMS_ENABLED=true
SMS_PROVIDER=aws_sns
AWS_REGION=ap-south-1
AWS_ACCESS_KEY_ID=AKIAxxxxxxxxxxxxxxxx
AWS_SECRET_ACCESS_KEY=your_secret_key_here
```

#### Step 4: Install Boto3 Library
```bash
pip install boto3
pip freeze > requirements.txt
```

#### Pricing (India)
- India SMS: $0.00645 per message (~₹0.50)
- No monthly fees, pay per use

## Testing SMS Setup

### Test Without Real SMS (Development)
Set `SMS_ENABLED=false` in your `.env` file. The system will log SMS messages instead of sending them:

```bash
SMS_ENABLED=false
```

Check logs:
```bash
# You'll see in console:
INFO: SMS disabled. Would send to +919876543210: HostelOS Alert: ...
```

### Test With Real SMS
1. Set `SMS_ENABLED=true`
2. Configure Twilio or AWS credentials
3. Ensure student has parent phone in profile
4. Create and approve a gate pass
5. Scan exit → Parent receives SMS
6. Scan entry → Parent receives SMS

## Deployment on Render

### Step 1: Add Environment Variables
1. Go to Render Dashboard
2. Select your service
3. Go to **Environment** tab
4. Add these variables:
   ```
   SMS_ENABLED=true
   SMS_PROVIDER=twilio
   TWILIO_ACCOUNT_SID=ACxxxxxxx...
   TWILIO_AUTH_TOKEN=your_token...
   TWILIO_PHONE_NUMBER=+1234567890
   ```

### Step 2: Update requirements.txt
Ensure `twilio` is in your `requirements.txt`:
```bash
git add requirements.txt
git commit -m "Add Twilio SMS support"
git push origin main
```

### Step 3: Verify Deployment
1. Render auto-deploys on push
2. Check logs: Render Dashboard → Logs
3. Look for: "Twilio SMS service initialized"

## Troubleshooting

### SMS Not Sending

**Check 1: SMS Enabled?**
```bash
# Check environment variable
echo $SMS_ENABLED  # Should be "true"
```

**Check 2: Parent Phone Number?**
- Go to student profile
- Verify parent_phone field is filled
- Format: 10 digits (9876543210)

**Check 3: Twilio Credentials?**
```bash
# Check if credentials are set
echo $TWILIO_ACCOUNT_SID
echo $TWILIO_AUTH_TOKEN
echo $TWILIO_PHONE_NUMBER
```

**Check 4: View Logs**
```bash
# Local development
python app.py  # Watch console for SMS logs

# Production (Render)
# Go to: Render Dashboard → Your Service → Logs
# Search for: "SMS sent" or "Failed to send SMS"
```

**Check 5: Twilio Trial Limitations**
- Trial accounts can only send to verified numbers
- Verify parent numbers in Twilio Console → Phone Numbers → Verified Caller IDs

### Common Errors

#### Error: "Twilio library not installed"
**Solution:**
```bash
pip install twilio
pip freeze > requirements.txt
git add requirements.txt
git commit -m "Add twilio dependency"
git push
```

#### Error: "The number +91XXXXXXXXXX is unverified" (Trial Account)
**Solution:**
1. Go to Twilio Console
2. Phone Numbers → Verified Caller IDs
3. Add parent's phone number
4. Enter verification code
5. OR upgrade to paid account (remove restrictions)

#### Error: "Invalid phone number format"
**Solution:**
- Ensure 10-digit format: 9876543210
- System auto-adds +91 for India
- For other countries, add full number with country code

## Cost Estimation

### For 500 Students
- Average 2 exits/entries per student per week
- 500 students × 2 events = 1000 events/week
- 1000 × 2 SMS (exit + entry) = 2000 SMS/week
- 2000 × 4 weeks = **8000 SMS/month**

**Monthly Cost:**
- Twilio India: 8000 × ₹0.40 = **₹3,200/month**
- AWS SNS India: 8000 × ₹0.50 = **₹4,000/month**

### Cost Optimization Tips
1. **Batch notifications** - Send daily summary instead of real-time
2. **Opt-in only** - Let students/parents opt-in for SMS
3. **Email alternative** - Offer email notifications (free)
4. **WhatsApp Business API** - Lower cost alternative

## Disabling SMS

To disable SMS notifications:

```bash
# In .env or Render environment
SMS_ENABLED=false
```

System will log notifications but not send actual SMS.

## Support

### Twilio Support
- Console: [https://console.twilio.com](https://console.twilio.com)
- Docs: [https://www.twilio.com/docs/sms](https://www.twilio.com/docs/sms)
- Support: [https://support.twilio.com](https://support.twilio.com)

### AWS SNS Support
- Console: [https://console.aws.amazon.com/sns](https://console.aws.amazon.com/sns)
- Docs: [https://docs.aws.amazon.com/sns/](https://docs.aws.amazon.com/sns/)

## Code Files Modified

- ✅ `app/services/sms_service.py` - SMS service implementation
- ✅ `app/gate_pass/services.py` - Added SMS on exit/entry
- ✅ `config.py` - SMS configuration settings
- ✅ `.env.example` - SMS environment variables
- ✅ `SMS_SETUP_GUIDE.md` - This guide

## Next Steps

1. ✅ Calendar picker fixed
2. ✅ SMS notifications added
3. ⏳ Add Twilio credentials to Render
4. ⏳ Update requirements.txt with `twilio`
5. ⏳ Deploy to production
6. ⏳ Test with real gate pass workflow

---

**Ready to go! 🚀**

SMS notifications will keep parents informed automatically.
