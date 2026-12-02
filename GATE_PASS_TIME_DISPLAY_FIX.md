# Gate Pass Time Display - Current Time Fix

## Changes Made

### Problem
Gate pass tracking was storing times in UTC (Coordinated Universal Time), which could show incorrect dates/times in the Indian context (IST - Indian Standard Time is UTC+5:30).

### Solution
Changed all gate pass time recording to use **local system time** (IST) instead of UTC.

## Files Modified

### 1. `app/gate_pass/services.py`
**Changed from UTC to local time:**

```python
# Before:
gate_pass.exit_time = datetime.now(timezone.utc)
gate_pass.entry_time = datetime.now(timezone.utc)

# After:
gate_pass.exit_time = datetime.now()
gate_pass.entry_time = datetime.now()
```

**Functions updated:**
- `review_gate_pass()` - Reviewed timestamp
- `scan_exit()` - Exit time recording
- `scan_entry()` - Entry time recording
- `mark_overdue_passes()` - Overdue checking

### 2. `app/gate_pass/routes.py`
**Simplified timezone comparison:**

```python
# Before:
entry_time = gate_pass.entry_time
expected_return = gate_pass.expected_return_date
if entry_time.tzinfo is None:
    entry_time = entry_time.replace(tzinfo=timezone.utc)
if expected_return.tzinfo is None:
    expected_return = expected_return.replace(tzinfo=timezone.utc)
was_overdue = entry_time > expected_return

# After:
was_overdue = gate_pass.entry_time > gate_pass.expected_return_date
```

### 3. `app/templates/gate_pass/admin/all_passes.html`
**Added year to time display for clarity:**

```html
<!-- Before: -->
{{ gp.exit_time.strftime('%d %b %I:%M %p') }}

<!-- After: -->
{{ gp.exit_time.strftime('%d %b %Y %I:%M %p') }}
```

## Result

### Gate Pass Tracking Table Now Shows:
✅ **Exit Time**: Exact date and time when student scanned out  
   Example: `02 Dec 2024 12:29 PM`

✅ **Entry Time**: Exact date and time when student scanned back in  
   Example: `02 Dec 2024 12:25 PM`

✅ **Scanner Name**: Shows which security personnel scanned them  
   Example: `by Mike Security`

### Scanner Interface Shows:
✅ **Exit Response**: Shows destination, expected return, and exit OTP
✅ **Entry Response**: Shows exit time, entry time, and overdue status

## Time Format
- **Format**: `DD MMM YYYY HH:MM AM/PM`
- **Example**: `03 Dec 2024 05:58 PM`
- **Timezone**: Local system time (IST for Indian deployment)

## Testing
1. Login as security user: `security1` / `password`
2. Navigate to `/gate-pass/scan`
3. Scan a valid gate pass QR code or OTP
4. Check `/gate-pass/all` - times will show current local time
5. Times are now accurate and reflect actual scan time

## Notes
- All new scans will use current local time
- Old database records (if any had UTC) remain as-is
- System now consistently uses local time throughout gate pass module
- No timezone conversion needed in templates
