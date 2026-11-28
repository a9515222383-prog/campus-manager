# Payment Gateway Integration Guide

## Current System vs. Production System

### Current Demo System ✅
**What happens now:**
1. Student scans QR code
2. Pays via UPI app
3. Returns to browser
4. Clicks "I've Paid - Confirm Payment"
5. **System automatically updates:**
   - Creates payment record
   - Updates invoice
   - Changes status
   - Shows success page

**Limitation:** Requires manual confirmation click

---

### Production System (Automatic Verification) 🎯

**What we want:**
1. Student scans QR code
2. Pays via UPI app
3. **Payment gateway automatically notifies our system**
4. **System updates without user clicking anything**
5. Shows success page automatically

**Benefits:**
- ✅ No manual confirmation needed
- ✅ Real payment verification
- ✅ Prevents fraud (can't fake payment)
- ✅ Instant updates
- ✅ Better UX

---

## Popular Indian Payment Gateways

### 1. **Razorpay** (Recommended)
- ✅ Best for UPI in India
- ✅ Easy integration
- ✅ Good documentation
- ✅ Free sandbox for testing
- ✅ 2% transaction fee
- 🌐 https://razorpay.com

### 2. **Cashfree**
- ✅ Lower fees (1.9%)
- ✅ Good UPI support
- ✅ Quick settlement
- 🌐 https://cashfree.com

### 3. **PayU**
- ✅ Established player
- ✅ Multiple payment methods
- ✅ Good for large businesses
- 🌐 https://payu.in

### 4. **Instamojo**
- ✅ Good for small businesses
- ✅ Easy setup
- ✅ No setup fee
- 🌐 https://instamojo.com

---

## Integration Steps (Using Razorpay)

### Step 1: Create Razorpay Account

```bash
1. Go to https://razorpay.com
2. Sign up for account
3. Complete KYC verification
4. Get API keys from dashboard
```

**You'll get:**
- API Key: `rzp_test_XXXXXXXXXXXXX` (for testing)
- API Secret: `XXXXXXXXXXXXXXXXXXXXXXXX`

---

### Step 2: Install Razorpay SDK

```bash
pip install razorpay
```

Add to `requirements.txt`:
```
razorpay==1.4.1
```

---

### Step 3: Add Config

In `.env`:
```bash
# Razorpay Configuration
RAZORPAY_KEY_ID=rzp_test_XXXXXXXXXXXXX
RAZORPAY_KEY_SECRET=XXXXXXXXXXXXXXXXXXXXXXXX
RAZORPAY_WEBHOOK_SECRET=whsec_XXXXXXXXXXXXXX
```

In `config.py`:
```python
class Config:
    # ... existing config ...
    
    # Razorpay settings
    RAZORPAY_KEY_ID = os.environ.get('RAZORPAY_KEY_ID')
    RAZORPAY_KEY_SECRET = os.environ.get('RAZORPAY_KEY_SECRET')
    RAZORPAY_WEBHOOK_SECRET = os.environ.get('RAZORPAY_WEBHOOK_SECRET')
```

---

### Step 4: Create Payment Service

Create `app/services/payment_gateway.py`:

```python
import razorpay
from flask import current_app
import hmac
import hashlib

class PaymentGateway:
    """Razorpay payment gateway integration"""
    
    def __init__(self):
        self.client = razorpay.Client(
            auth=(
                current_app.config['RAZORPAY_KEY_ID'],
                current_app.config['RAZORPAY_KEY_SECRET']
            )
        )
    
    def create_payment_link(self, invoice, amount_paise):
        """Create UPI payment link with QR code"""
        try:
            payment_link = self.client.payment_link.create({
                "amount": amount_paise,  # Amount in paise
                "currency": "INR",
                "description": f"Payment for invoice {invoice.invoice_number}",
                "customer": {
                    "name": invoice.student.user.full_name,
                    "email": invoice.student.user.email,
                    "contact": invoice.student.parent_phone or ""
                },
                "notify": {
                    "sms": True,
                    "email": True
                },
                "reminder_enable": True,
                "notes": {
                    "invoice_id": invoice.id,
                    "invoice_number": invoice.invoice_number,
                    "student_id": invoice.student_id
                },
                "callback_url": current_app.config['BASE_URL'] + f"/students/payment-callback/{invoice.id}",
                "callback_method": "get"
            })
            
            return {
                'success': True,
                'payment_link_id': payment_link['id'],
                'short_url': payment_link['short_url'],
                'qr_code': payment_link.get('qr_code'),
                'upi_link': payment_link.get('upi_link')
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_webhook_signature(self, payload, signature):
        """Verify Razorpay webhook signature"""
        webhook_secret = current_app.config['RAZORPAY_WEBHOOK_SECRET']
        
        expected_signature = hmac.new(
            webhook_secret.encode('utf-8'),
            payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(expected_signature, signature)
    
    def verify_payment_signature(self, order_id, payment_id, signature):
        """Verify payment signature"""
        try:
            self.client.utility.verify_payment_signature({
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            })
            return True
        except:
            return False
    
    def get_payment_details(self, payment_id):
        """Get payment details from Razorpay"""
        try:
            payment = self.client.payment.fetch(payment_id)
            return {
                'success': True,
                'payment': payment
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

# Helper function
def get_payment_gateway():
    """Get payment gateway instance"""
    return PaymentGateway()
```

---

### Step 5: Update UPI Payment Route

In `app/students/routes.py`:

```python
@students_bp.route("/upi-payment/<int:invoice_id>")
@login_required
def upi_payment(invoice_id):
    """UPI payment page with Razorpay integration"""
    if not hasattr(current_user, "student_profile"):
        flash("Student profile required.", "warning")
        return redirect(url_for("main.dashboard"))
    
    from app.models import Invoice
    from app.services.payment_gateway import get_payment_gateway
    
    invoice = Invoice.query.get_or_404(invoice_id)
    
    # Verify invoice belongs to student
    if invoice.student_id != current_user.student_profile.id:
        flash("You can only pay your own invoices.", "danger")
        return redirect(url_for("students.my_fees"))
    
    # Check if already paid
    if invoice.balance_due <= 0:
        flash("This invoice is already fully paid.", "info")
        return redirect(url_for("students.my_fees"))
    
    # Create payment link with Razorpay
    gateway = get_payment_gateway()
    payment_link = gateway.create_payment_link(invoice, invoice.balance_due)
    
    if not payment_link['success']:
        flash("Failed to create payment link. Please try again.", "danger")
        return redirect(url_for("students.my_fees"))
    
    # Store payment link ID in session for verification
    session['payment_link_id'] = payment_link['payment_link_id']
    
    return render_template(
        "students/upi_payment_razorpay.html",
        invoice=invoice,
        payment_link=payment_link
    )
```

---

### Step 6: Create Webhook Endpoint

Add webhook route in `app/students/routes.py`:

```python
from flask import request
import json

@students_bp.route("/payment-webhook", methods=["POST"])
def payment_webhook():
    """Razorpay webhook for automatic payment verification"""
    from app.services.payment_gateway import get_payment_gateway
    from app.models import Invoice, Payment
    from datetime import datetime
    
    # Get webhook data
    payload = request.get_data(as_text=True)
    signature = request.headers.get('X-Razorpay-Signature')
    
    # Verify signature
    gateway = get_payment_gateway()
    if not gateway.verify_webhook_signature(payload, signature):
        return jsonify({'status': 'error', 'message': 'Invalid signature'}), 400
    
    # Parse webhook data
    data = json.loads(payload)
    event = data['event']
    
    if event == 'payment.captured':
        # Payment successful!
        payment_entity = data['payload']['payment']['entity']
        
        # Extract invoice ID from notes
        invoice_id = payment_entity['notes'].get('invoice_id')
        if not invoice_id:
            return jsonify({'status': 'error', 'message': 'No invoice ID'}), 400
        
        # Get invoice
        invoice = Invoice.query.get(invoice_id)
        if not invoice:
            return jsonify({'status': 'error', 'message': 'Invoice not found'}), 404
        
        # Check if payment already recorded
        existing_payment = Payment.query.filter_by(
            transaction_id=payment_entity['id']
        ).first()
        
        if existing_payment:
            return jsonify({'status': 'success', 'message': 'Already processed'}), 200
        
        # Create payment record
        payment = Payment(
            payment_number=generate_payment_number(),
            invoice_id=invoice.id,
            amount=payment_entity['amount'],  # Already in paise
            payment_method='upi',
            transaction_id=payment_entity['id'],
            received_by=invoice.student.user_id,
            notes=f"Razorpay payment - {payment_entity['method']}"
        )
        
        # Update invoice
        invoice.paid_amount += payment_entity['amount']
        
        if invoice.paid_amount >= invoice.total_amount:
            invoice.status = 'paid'
        elif invoice.paid_amount > 0:
            invoice.status = 'partial'
        
        db.session.add(payment)
        db.session.commit()
        
        # TODO: Send confirmation email/SMS to student
        
        return jsonify({'status': 'success'}), 200
    
    return jsonify({'status': 'success'}), 200
```

---

### Step 7: Create Payment Callback Route

```python
@students_bp.route("/payment-callback/<int:invoice_id>")
@login_required
def payment_callback(invoice_id):
    """Handle payment callback after successful payment"""
    from app.models import Invoice, Payment
    
    # Get payment ID from query params
    payment_id = request.args.get('razorpay_payment_id')
    payment_link_id = request.args.get('razorpay_payment_link_id')
    
    if not payment_id:
        flash("Payment ID not found", "danger")
        return redirect(url_for("students.my_fees"))
    
    # Get invoice
    invoice = Invoice.query.get_or_404(invoice_id)
    
    # Find payment record (should be created by webhook)
    payment = Payment.query.filter_by(transaction_id=payment_id).first()
    
    if payment:
        # Payment verified! Show success page
        session['payment_success'] = {
            'payment_number': payment.payment_number,
            'amount': payment.amount / 100,
            'invoice_number': invoice.invoice_number,
            'payment_method': 'upi',
            'transaction_id': payment.transaction_id,
            'remaining_balance': invoice.balance_due / 100
        }
        return redirect(url_for("students.payment_success"))
    else:
        # Payment not yet processed (webhook delay)
        flash("Payment is being verified. Please wait...", "info")
        return redirect(url_for("students.my_fees"))
```

---

### Step 8: Update Template

Create `app/templates/students/upi_payment_razorpay.html`:

```html
{% extends "base.html" %}

{% block title %}UPI Payment{% endblock %}

{% block content %}
<div class="container-fluid">
    <div class="row justify-content-center">
        <div class="col-lg-8 col-xl-6">
            <div class="card shadow-lg">
                <div class="card-header bg-primary text-white text-center py-4">
                    <h3>Pay via UPI</h3>
                </div>
                
                <div class="card-body text-center p-5">
                    <h5>Invoice: {{ invoice.invoice_number }}</h5>
                    <h2 class="text-success my-4">₹{{ "%.2f"|format(invoice.balance_due/100) }}</h2>
                    
                    <!-- Razorpay QR Code -->
                    {% if payment_link.qr_code %}
                    <img src="{{ payment_link.qr_code }}" 
                         alt="UPI QR Code" 
                         class="img-fluid mb-4"
                         style="max-width: 300px;">
                    {% endif %}
                    
                    <!-- Payment Link -->
                    <div class="mb-4">
                        <a href="{{ payment_link.short_url }}" 
                           class="btn btn-success btn-lg"
                           target="_blank">
                            <i class="bi bi-upi"></i> Pay with UPI
                        </a>
                    </div>
                    
                    <!-- UPI Link (for mobile) -->
                    {% if payment_link.upi_link %}
                    <div class="mb-4">
                        <a href="{{ payment_link.upi_link }}" 
                           class="btn btn-outline-primary">
                            Open UPI App Directly
                        </a>
                    </div>
                    {% endif %}
                    
                    <div class="alert alert-info">
                        <p class="mb-0">
                            <i class="bi bi-info-circle"></i>
                            After payment, you'll be automatically redirected.
                            <strong>No need to click any confirmation button!</strong>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<script>
// Poll for payment status (optional - for immediate feedback)
let pollInterval = setInterval(function() {
    fetch('/students/check-payment-status/{{ invoice.id }}')
        .then(response => response.json())
        .then(data => {
            if (data.paid) {
                clearInterval(pollInterval);
                window.location.href = '/students/payment-success';
            }
        });
}, 3000); // Check every 3 seconds

// Stop polling after 5 minutes
setTimeout(function() {
    clearInterval(pollInterval);
}, 300000);
</script>
{% endblock %}
```

---

### Step 9: Configure Webhook in Razorpay Dashboard

1. Login to Razorpay Dashboard
2. Go to Settings → Webhooks
3. Click "Add Webhook"
4. Enter URL: `https://yourdomain.com/students/payment-webhook`
5. Select events:
   - payment.captured
   - payment.failed
6. Set webhook secret (copy to .env)
7. Save

---

## Comparison: Manual vs Automatic

### Manual Confirmation (Current)
```
1. Student scans QR → 2 seconds
2. Pays in UPI app → 10 seconds
3. Returns to browser → 3 seconds
4. Clicks "I've Paid" → 2 seconds
5. System updates → Instant
Total: ~17 seconds + manual step
```

### Automatic Verification (Razorpay)
```
1. Student scans QR → 2 seconds
2. Pays in UPI app → 10 seconds
3. Razorpay webhook fires → 1 second
4. System updates automatically → Instant
5. User redirected automatically → Instant
Total: ~13 seconds, fully automatic!
```

---

## Testing

### Test Mode (Razorpay)
1. Use test API keys (rzp_test_...)
2. Use test UPI: success@razorpay
3. Payments don't actually charge money
4. Webhooks still fire

### Test Payment Flow:
```bash
# In Razorpay test mode
UPI ID: success@razorpay → Payment succeeds
UPI ID: failure@razorpay → Payment fails
```

---

## Costs

### Razorpay Pricing:
- **UPI:** 2% per transaction
- **No setup fee**
- **No annual fee**
- **Instant settlement:** +0.5%

**Example:**
- Payment: ₹10,000
- Fee: ₹200 (2%)
- You receive: ₹9,800

---

## Security Considerations

1. **Webhook Signature Verification** ✅
   - Always verify webhook signatures
   - Prevents fake payment notifications

2. **HTTPS Required** ✅
   - Payment gateway requires HTTPS
   - Get SSL certificate (Let's Encrypt free)

3. **Store Secrets Securely** ✅
   - Use environment variables
   - Never commit to git

4. **Transaction ID Validation** ✅
   - Check for duplicate payments
   - Prevent double-crediting

---

## Deployment Checklist

- [ ] Sign up for Razorpay account
- [ ] Complete KYC verification
- [ ] Get API keys
- [ ] Install razorpay package
- [ ] Add config to .env
- [ ] Create payment service
- [ ] Update routes
- [ ] Create webhook endpoint
- [ ] Deploy with HTTPS
- [ ] Configure webhook in dashboard
- [ ] Test with test keys
- [ ] Switch to live keys for production

---

## Current vs Future

### ✅ What Works Now (Demo):
- UPI QR code generation
- Manual payment confirmation
- Partial payments
- Invoice updates
- Success page

### 🚀 What Razorpay Adds:
- **Automatic payment verification**
- Real transaction IDs
- Payment gateway dashboard
- Refund support
- Failed payment handling
- Email/SMS notifications
- Better security
- Settlement to bank account

---

## Recommendation

**For Testing:** Current system is perfect ✅
- No costs
- Fast development
- Easy testing
- Works well

**For Production:** Integrate Razorpay 🎯
- Professional
- Secure
- Automatic
- Trustworthy
- Required for real payments

---

## Summary

**Current System:**
```
Scan QR → Pay → Click "I've Paid" → Updates automatically
```

**With Razorpay:**
```
Scan QR → Pay → Automatically updates → Done!
```

The only difference is removing the manual "I've Paid" button. Everything else updates automatically in both cases!

**Ready to integrate? Let me know and I'll help with the implementation!** 🚀
