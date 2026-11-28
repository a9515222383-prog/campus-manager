# ✅ Partial Payment Feature - COMPLETE

## Overview
Students can now pay any amount from ₹1 up to the full balance due. This allows for split/partial payments for testing and real-world scenarios.

---

## What's New

### 1. **Editable Amount Input**
- Student sees total balance due
- Can enter custom amount to pay
- Minimum: ₹1
- Maximum: Full balance due
- Validates input in real-time

### 2. **Dynamic QR Code**
- QR code regenerates when amount changes
- Always reflects the current entered amount
- No need to refresh page

### 3. **Partial Payment Tracking**
- Invoice status updates to "partial" if not fully paid
- Success page shows remaining balance
- Student can make multiple payments until fully paid

---

## User Flow

```
1. Student clicks "Pay Online" on invoice
2. Clicks "UPI Payment"
3. Sees:
   - Total Balance Due: ₹50,000.00
   - Amount to Pay: [Editable input with ₹50,000.00]
   - QR Code for that amount
4. Student changes amount to ₹5,000.00
5. QR Code automatically updates
6. Student scans QR, pays ₹5,000
7. Clicks "I've Paid"
8. Success page shows:
   - Amount Paid: ₹5,000.00
   - Remaining Balance: ₹45,000.00 ⚠️
9. Can repeat for remaining amount
```

---

## UI Changes

### UPI Payment Page:

**Before:**
```
Amount to Pay
₹50,000.00 (fixed, not editable)
```

**After:**
```
Total Balance Due
₹50,000.00

Amount to Pay:
┌──────────────────┐
│ ₹ 50000.00       │  ← Editable!
└──────────────────┘
Enter amount (Min: ₹1, Max: ₹50,000.00)

[QR Code - Updates when amount changes]
```

### Success Page:

**For Full Payment:**
```
✓ Congratulations!
Amount Paid: ₹50,000.00
Status: Fully Paid
```

**For Partial Payment:**
```
✓ Congratulations!
Amount Paid: ₹5,000.00

⚠️ Remaining Balance: ₹45,000.00
This was a partial payment. You can pay 
the remaining balance anytime.
```

---

## Technical Implementation

### Frontend (upi_payment.html)

**Amount Input:**
```html
<input type="number" 
       id="paymentAmount" 
       value="50000.00"
       min="1"
       max="50000.00"
       step="0.01"
       onchange="updateAmount()">
```

**JavaScript:**
```javascript
// Get current amount
function getPaymentAmount() {
    return parseFloat(document.getElementById('paymentAmount').value);
}

// Regenerate QR when amount changes
function updateAmount() {
    let amount = getPaymentAmount();
    // Validate
    if (amount < 1) amount = 1;
    if (amount > MAX_AMOUNT) amount = MAX_AMOUNT;
    // Regenerate QR
    generateQRCode();
}
```

### Backend (routes.py)

**Get Amount from Form:**
```python
amount_rupees = float(request.form.get('amount', invoice.balance_due / 100))
amount_paise = int(amount_rupees * 100)

# Validate
if amount_paise < 100:  # Min ₹1
    flash("Minimum payment amount is ₹1", "danger")
    return redirect(...)

if amount_paise > invoice.balance_due:
    flash("Payment amount cannot exceed balance due.", "danger")
    return redirect(...)
```

**Update Invoice:**
```python
# Add payment amount
invoice.paid_amount += amount_paise

# Update status
if invoice.paid_amount >= invoice.total_amount:
    invoice.status = "paid"
elif invoice.paid_amount > 0:
    invoice.status = "partial"  # Partially paid
```

---

## Payment Scenarios

### Scenario 1: Full Payment
```
Invoice: ₹50,000
Student pays: ₹50,000
Status: "paid"
Remaining: ₹0
```

### Scenario 2: Single Partial Payment
```
Invoice: ₹50,000
Student pays: ₹10,000
Status: "partial"
Remaining: ₹40,000
```

### Scenario 3: Multiple Partial Payments
```
Invoice: ₹50,000

Payment 1: ₹5,000
Status: "partial"
Remaining: ₹45,000

Payment 2: ₹20,000
Status: "partial"
Remaining: ₹25,000

Payment 3: ₹25,000
Status: "paid"
Remaining: ₹0
```

### Scenario 4: Testing with Small Amount
```
Invoice: ₹50,000
Student pays: ₹1 (for testing)
Status: "partial"
Remaining: ₹49,999
```

---

## Validation Rules

### Amount Validation:
- ✅ Minimum: ₹1 (100 paise)
- ✅ Maximum: Balance due
- ✅ Must be a valid number
- ✅ Automatically corrected if out of range
- ✅ Updates QR code in real-time

### Payment Validation:
- ✅ Invoice must exist
- ✅ Belongs to current student
- ✅ Not already fully paid
- ✅ Amount within valid range
- ✅ Creates payment record
- ✅ Updates invoice status

---

## Testing Guide

### Test 1: Minimum Amount
```
1. Go to UPI payment page
2. Change amount to ₹1
3. QR code updates
4. Pay ₹1
5. Success page shows ₹1 paid, ₹49,999 remaining
```

### Test 2: Custom Amount
```
1. Go to UPI payment page
2. Change amount to ₹5,000
3. QR code updates
4. Scan and verify UPI app shows ₹5,000
5. Complete payment
6. Success page shows ₹5,000 paid
```

### Test 3: Multiple Payments
```
1. Pay ₹10,000 → Status: partial
2. Pay ₹15,000 → Status: partial
3. Pay ₹25,000 → Status: paid
4. Total: ₹50,000 ✓
```

### Test 4: Invalid Amount
```
1. Try to enter ₹0 → Auto-corrected to ₹1
2. Try to enter ₹60,000 (over balance) → Auto-corrected to ₹50,000
3. Try negative → Auto-corrected to ₹1
```

---

## Benefits

### For Students:
- ✅ Pay what they can afford
- ✅ Split large payments
- ✅ Test with small amounts
- ✅ See remaining balance clearly
- ✅ Flexible payment schedule

### For Testing:
- ✅ Test with ₹1 instead of full amount
- ✅ Verify QR code updates
- ✅ Test partial payment logic
- ✅ Test multiple payments
- ✅ No need for large test payments

### For Administration:
- ✅ Track partial payments
- ✅ Invoice status shows "partial"
- ✅ Can see payment history
- ✅ Flexible payment plans
- ✅ Better cash flow management

---

## Files Modified

### 1. `app/templates/students/upi_payment.html`
**Changes:**
- Added editable amount input field
- Shows total balance vs. amount to pay
- Min/max validation in HTML
- Dynamic QR generation on amount change
- Updated JavaScript functions

### 2. `app/students/routes.py`
**Changes:**
- `confirm_upi_payment()` now accepts custom amount
- Validates amount (min ₹1, max balance due)
- Updates invoice with partial payment
- Sets status to "partial" if not fully paid
- Passes remaining balance to success page

### 3. `app/templates/students/payment_success.html`
**Changes:**
- Shows remaining balance if partial payment
- Warning alert for partial payments
- Indicates student can pay remaining anytime

---

## API/Form Data

### POST to /confirm-upi-payment/<id>
**Form Data:**
```
amount: 5000.50  (in rupees)
```

**Backend Processing:**
```python
amount_rupees = 5000.50
amount_paise = 500050  # Convert to paise
```

**Response:**
- Redirect to success page
- Session data includes remaining_balance

---

## Edge Cases Handled

1. **Amount < ₹1:**
   - Auto-corrected to ₹1
   - Flash message shown

2. **Amount > Balance:**
   - Auto-corrected to max balance
   - Flash message shown

3. **Invalid Input (text, negative):**
   - HTML validation prevents submission
   - JavaScript validates on change

4. **Already Fully Paid:**
   - Redirects with info message
   - Cannot make additional payment

5. **Decimal Amounts:**
   - Supported (₹100.50 works)
   - Properly converted to paise

---

## Status Indicators

### Invoice Status Values:
- **"pending"** - No payments yet
- **"partial"** - Partially paid (paid_amount > 0, < total_amount)
- **"paid"** - Fully paid (paid_amount >= total_amount)

### Display:
- Pending: Red badge
- Partial: Yellow/orange badge ⚠️
- Paid: Green badge ✓

---

## Example QR Codes

### Full Amount (₹50,000):
```
upi://pay?pa=9515222383@ybl&pn=HostelOS&tn=Payment for INV-001&am=50000.00&cu=INR
```

### Partial Amount (₹5,000):
```
upi://pay?pa=9515222383@ybl&pn=HostelOS&tn=Payment for INV-001&am=5000.00&cu=INR
```

### Test Amount (₹1):
```
upi://pay?pa=9515222383@ybl&pn=HostelOS&tn=Payment for INV-001&am=1.00&cu=INR
```

---

## Success Criteria

- [x] Amount input field editable
- [x] Min validation (₹1)
- [x] Max validation (balance due)
- [x] QR code regenerates on amount change
- [x] Backend accepts custom amount
- [x] Partial payment creates record
- [x] Invoice status updates to "partial"
- [x] Success page shows remaining balance
- [x] Can make multiple payments
- [x] Total can reach full amount
- [x] Invoice status changes to "paid" when complete

---

## Status

**✅ PARTIAL PAYMENT FEATURE COMPLETE**

Students can now:
- Pay any amount from ₹1 to full balance
- QR code updates automatically
- Make multiple payments
- See remaining balance after each payment
- Perfect for testing with small amounts! 🎉

---

## Quick Test

1. Login as student
2. Go to My Fees → Pay Online → UPI Payment
3. Change amount from ₹50,000 to ₹100
4. Watch QR code regenerate
5. Pay ₹100 (or just ₹1 for testing!)
6. See success with remaining balance shown

**Ready for split payments!** 💰
