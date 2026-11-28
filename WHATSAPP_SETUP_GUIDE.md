# WhatsApp Business API Setup Guide 📱

## Why WhatsApp is Better for 3000 Students

### 💰 Cost Comparison

| Method | Setup Cost | Per Message | 24,000 msgs/month | Annual Cost |
|--------|-----------|-------------|-------------------|-------------|
| **SMS** | Free | ₹0.40 | ₹9,600 | ₹115,200 |
| **WhatsApp** | Free | ₹0.20* | ₹4,600 | ₹55,200 |
| **Savings** | - | -50% | **₹5,000/month** | **₹60,000/year** |

*First 1000 conversations/month FREE

### ✅ WhatsApp Advantages

1. **Much Cheaper** - 50-80% cost reduction
2. **Rich Formatting** - Bold text, emojis, better presentation
3. **Higher Engagement** - 98% open rate vs 20% for SMS
4. **Delivery Confirmation** - Know if parent read the message
5. **Two-way Communication** - Parents can reply with questions
6. **Media Support** - Can send photos, PDFs (future enhancement)
7. **No Character Limit** - Full details in one message
8. **Verified Business** - Green checkmark increases trust

### 📊 Scale Calculation (3000 Students)

**Assumptions:**
- 3000 students
- 2 exits per student per week (average)
- 2 messages per exit (exit + entry)

**Monthly Volume:**
- 3000 students × 2 exits/week × 4 weeks = 24,000 exits
- 24,000 × 2 messages = 48,000 messages/month

**Monthly Cost:**
- SMS: 48,000 × ₹0.40 = ₹19,200
- WhatsApp: (48,000 - 1000 free) × ₹0.20 = ₹9,400
- **Savings: ₹9,800/month or ₹117,600/year** 💰

## Setup Options

### Option 1: Twilio WhatsApp Sandbox (Quick Testing)

**Best for**: Testing and development (FREE)

#### Step 1: Sign up for Twilio
1. Go to https://www.twilio.com/try-twilio
2. Sign up (takes 2 minutes)
3. Get $15 free credit

#### Step 2: Access WhatsApp Sandbox
1. In Twilio Console, go to: **Messaging → Try it out → Send a WhatsApp message**
2. You'll see a sandbox number: `+1 415 523 8886`
3. Follow instructions to join sandbox

#### Step 3: Configure Application
Update `.env` file:
```bash
WHATSAPP_ENABLED=true
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
# Sandbox number (provided by Twilio)
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

#### Step 4: Join Sandbox (For Testing)
1. Send WhatsApp message to: `+1 415 523 8886`
2. Message: `join <your-sandbox-code>` (shown in Twilio Console)
3. You'll receive confirmation
4. Now you can receive WhatsApp notifications!

**Limitations:**
- ⚠️ Only people who "join" your sandbox can receive messages
- ⚠️ Sandbox expires after 3 days of inactivity
- ✅ Perfect for testing with your phone (9515222383)

---

### Option 2: WhatsApp Business API (Production)

**Best for**: Production use with 3000 students

#### Requirements
1. **Facebook Business Manager Account**
2. **Verified Business** (documentation required)
3. **WhatsApp Business Account** (linked to your phone)

#### Step 1: Apply for WhatsApp Business API

**Via Twilio (Recommended):**
1. Go to Twilio Console
2. Navigate to: **Messaging → WhatsApp → Senders**
3. Click **Request to enable your Twilio numbers for WhatsApp**
4. Fill business information:
   - Business name
   - Business website
   - Business description
   - Use case: "Parent notifications for hostel management"

**Direct via Meta:**
1. Go to: https://business.facebook.com
2. Create Business Manager account
3. Apply for WhatsApp Business API
4. Wait for approval (1-2 weeks)

#### Step 2: Get Approval
Provide:
- Business registration documents
- Website URL
- Description of use case
- Sample message templates

**Typical approval time**: 3-5 business days

#### Step 3: Create Message Templates

WhatsApp requires pre-approved templates for notifications:

**Template 1: Gate Pass Exit**
```
Category: UTILITY
Name: hostel_exit_notification
Language: English

Message:
Hello {{1}},

Your ward {{2}} has exited the hostel.

Destination: {{3}}
Time: {{4}}

This is an automated notification from HostelOS.
```

**Template 2: Gate Pass Entry**
```
Category: UTILITY
Name: hostel_entry_notification
Language: English

Message:
Hello {{1}},

Your ward {{2}} has returned to the hostel.

Time: {{3}}
Status: {{4}}

This is an automated notification from HostelOS.
```

#### Step 4: Configure Production
```bash
WHATSAPP_ENABLED=true
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+919876543210  # Your approved number
```

#### Step 5: Deploy and Test
```bash
git push origin main
# Test with real parent phone numbers
# No sandbox joining required!
```

---

## Integration with Existing Code

The WhatsApp service is already integrated! It works alongside SMS:

```python
# In app/gate_pass/services.py

# Option 1: Use SMS
from app.services.sms_service import sms_service
sms_service.send_gate_pass_exit_notification(...)

# Option 2: Use WhatsApp (new!)
from app.services.whatsapp_service import whatsapp_service
whatsapp_service.send_gate_pass_exit_notification(...)

# Option 3: Use both (fallback)
# Try WhatsApp first, fallback to SMS if failed
if not whatsapp_service.send_gate_pass_exit_notification(...):
    sms_service.send_gate_pass_exit_notification(...)
```

## Message Comparison

### SMS (Current)
```
HostelOS Alert: Your ward Rahul Sharma has exited the hostel 
at 30-Oct-2026 02:30 PM. Destination: Home. 
This is an automated notification.
```
- Plain text only
- 160 character limit (longer messages = multiple SMS = higher cost)
- No formatting

### WhatsApp (New!)
```
*HostelOS Alert* 🏛️

Your ward *Rahul Sharma* has exited the hostel.

📍 Destination: Home
🕐 Time: 30-Oct-2026 02:30 PM

_This is an automated notification._
```
- ✅ Rich formatting (bold, italic, emojis)
- ✅ No character limit
- ✅ Better readability
- ✅ Professional appearance

## Testing WhatsApp Locally

### Step 1: Quick Sandbox Test
```bash
# Start Flask
python app.py

# Configure .env
WHATSAPP_ENABLED=true
TWILIO_ACCOUNT_SID=ACxxxxx...
TWILIO_AUTH_TOKEN=your_token
```

### Step 2: Join Sandbox
1. Send WhatsApp to: `+1 415 523 8886`
2. Message: `join <your-code>`
3. Receive confirmation

### Step 3: Test Workflow
1. Create gate pass as student
2. Approve as warden
3. Exit scan as security
4. **Check your phone - WhatsApp received!** 📱

### Step 4: Verify in Logs
```
✅ WhatsApp Business API initialized
📱 WhatsApp sent successfully. SID: SMxxxxx
Status: queued
```

## Production Deployment

### For Render
```bash
# Add environment variables
Render Dashboard → Environment → Add:

WHATSAPP_ENABLED=true
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886

# Push code
git push origin main
```

### For 3000 Students
1. **Get WhatsApp Business API approval** (production-ready)
2. **Create approved templates** (required by Meta)
3. **Test with small group first** (100 students)
4. **Monitor costs** in Twilio Console
5. **Scale to all 3000 students**

## Cost Management Features

### Built-in Cost Controls
```python
# In app/models/sms_preferences.py (already created)

# Daily limit per parent
sms_count_today = 10  # Max 10 messages/day

# Monthly limit per parent  
sms_count_month = 100  # Max 100 messages/month

# Daily digest option (1 message instead of many)
daily_digest = True  # Send summary at 8 PM

# Quiet hours (no messages during sleep)
quiet_hours_start = "11:00 PM"
quiet_hours_end = "7:00 AM"
```

## Monitoring and Analytics

### Twilio Console
1. **Message logs**: See all sent messages
2. **Delivery status**: Delivered, read, failed
3. **Cost tracking**: Real-time spend
4. **Error reports**: Failed messages

### Your Dashboard (Future)
Track:
- Messages sent per day
- Delivery rates
- Parent engagement (read receipts)
- Cost per student
- Failed delivery reasons

## Migration Strategy (SMS → WhatsApp)

### Phase 1: Testing (Week 1)
- Enable WhatsApp sandbox
- Test with 10 parents
- Verify formatting and delivery

### Phase 2: Pilot (Week 2-3)
- Get Business API approval
- Test with 100 students
- Gather feedback

### Phase 3: Gradual Rollout (Week 4-8)
- 500 students
- 1500 students
- 3000 students (full rollout)

### Phase 4: SMS Backup
- Keep SMS as fallback
- Use WhatsApp as primary
- SMS only if WhatsApp fails

## Compliance and Privacy

### WhatsApp Business Policy
✅ Allowed:
- Transactional notifications
- Account updates
- Service notifications

❌ Not Allowed:
- Marketing messages (without consent)
- Promotional content
- Spam

### GDPR Compliance
- ✅ Get parent consent
- ✅ Allow opt-out anytime
- ✅ Store minimal data
- ✅ Encrypt phone numbers
- ✅ Provide data deletion

## Troubleshooting

### Message Not Received
1. Check if recipient joined sandbox (testing)
2. Verify phone number format (+91xxxxxxxxxx)
3. Check Twilio Console logs
4. Verify templates are approved (production)

### "Sandbox Expired"
- Send `join <code>` again
- Or upgrade to production API

### Template Rejected
- Avoid promotional language
- Use approved template format
- Resubmit for approval

## Support Resources

### Twilio WhatsApp
- Docs: https://www.twilio.com/docs/whatsapp
- Templates: https://www.twilio.com/docs/whatsapp/tutorial/send-whatsapp-notification-messages-templates
- Pricing: https://www.twilio.com/whatsapp/pricing

### WhatsApp Business API
- Overview: https://business.whatsapp.com/products/business-platform
- Guidelines: https://www.whatsapp.com/legal/business-policy

---

## Quick Start Commands

### Enable WhatsApp
```bash
# Update .env
echo "WHATSAPP_ENABLED=true" >> .env

# Install dependencies (already done)
pip install twilio

# Test
python -c "from app.services.whatsapp_service import whatsapp_service; print(whatsapp_service.enabled)"
```

### Send Test Message
```python
from app.services.whatsapp_service import whatsapp_service

whatsapp_service.send_gate_pass_exit_notification(
    student_name="Rahul Sharma",
    parent_phone="9515222383",
    destination="Home", 
    exit_time="30-Oct-2026 02:30 PM"
)
```

---

## Recommendation for 3000 Students

1. **Start with SMS** (already implemented) ✅
2. **Test WhatsApp sandbox** (your phone 9515222383) 📱
3. **Apply for Business API** (takes 1-2 weeks) ⏳
4. **Migrate gradually** (100 → 500 → 3000 students) 📈
5. **Save ₹60,000/year** on notification costs! 💰

**WhatsApp is the future of hostel notifications!** 🚀
