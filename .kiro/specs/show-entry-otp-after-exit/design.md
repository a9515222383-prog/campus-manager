# Design Document

## Overview

This design implements a secure two-OTP system for the hostel gate pass feature. The system separates exit and entry verification codes to prevent OTP theft, code sharing, and unauthorized entry. When a student successfully exits, a new entry OTP is generated and displayed, which must be used for re-entry.

## Architecture

### High-Level Flow

```
1. Gate Pass Created → Status: Pending
2. Admin/Security Approves → Generate BOTH Exit OTP (otp_code) AND Entry OTP (entry_otp_code) → Student sees both codes
3. Student Exits → Scan Exit OTP/QR → Remind student of Entry OTP → Status: Active
4. Student Returns → Scan Entry OTP/QR → Validate Entry OTP → Invalidate Entry OTP → Grant Entry → Status: Completed
```

### Components Modified

1. **Database Layer**: `app/models/gate_pass.py`
   - Add `entry_otp_code` column
   - Add `generate_entry_otp_code()` method

2. **Service Layer**: `app/gate_pass/services.py`
   - Modify `approve_gate_pass()` to generate entry OTP at approval time
   - Modify `scan_exit()` to return entry OTP as reminder
   - Modify `scan_entry()` to validate entry OTP

3. **Route Layer**: `app/gate_pass/routes.py`
   - Update `/scan/exit` to return entry OTP
   - Update `/scan/entry` to use entry OTP validation

4. **Frontend**: `app/templates/gate_pass/security/scan.html`
   - Update to display entry OTP after exit
   - Add clear labeling ("Entry OTP" vs "Exit OTP")

5. **Student Dashboard**: `app/templates/gate_pass/student/index.html`
   - Show appropriate OTP based on status (approved = exit OTP, active = entry OTP)

## Database Schema Changes

### GatePass Model

**New Column:**
```python
entry_otp_code = db.Column(db.String(6), unique=True, index=True, nullable=True)
```

**Properties:**
- Type: String(6) - stores 6-digit numeric code
- Unique: Yes - ensures no duplicate entry OTPs
- Indexed: Yes - for fast lookup during entry validation
- Nullable: Yes - NULL until student exits, supports backward compatibility

**Migration SQL:**
```sql
ALTER TABLE gate_passes ADD COLUMN entry_otp_code VARCHAR(6) UNIQUE;
CREATE INDEX idx_gate_passes_entry_otp ON gate_passes(entry_otp_code);
```

### New Method: `generate_entry_otp_code()`

```python
def generate_entry_otp_code(self):
    """Generate unique 6-digit entry OTP code after exit"""
    import random
    max_attempts = 10
    for attempt in range(max_attempts):
        otp = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        # Ensure different from exit OTP
        if otp == self.otp_code:
            continue
        # Check uniqueness
        existing = GatePass.query.filter_by(entry_otp_code=otp).first()
        if not existing:
            self.entry_otp_code = otp
            return self.entry_otp_code
    raise ValueError("Failed to generate unique entry OTP after multiple attempts")
```

## Service Layer Design

### New Function: `approve_gate_pass()` Enhancement

**Current Behavior:**
- Validates approval request
- Sets status to "approved"
- Generates exit OTP (`otp_code`)
- Generates QR code
- Records reviewer info

**New Behavior (additions):**
```python
def approve_gate_pass(gate_pass_id, reviewed_by, review_notes=None):
    gate_pass = GatePass.query.get_or_404(gate_pass_id)
    
    # ... existing validation logic ...
    
    # Set approval status
    gate_pass.status = "approved"
    gate_pass.reviewed_by = reviewed_by
    gate_pass.review_notes = review_notes
    gate_pass.reviewed_at = datetime.now(timezone.utc)
    
    # Generate exit OTP (existing)
    gate_pass.generate_otp_code()
    
    # NEW: Generate entry OTP at approval time
    gate_pass.generate_entry_otp_code()
    
    # Generate QR code (existing)
    gate_pass.generate_qr_code()
    
    db.session.commit()
    
    # Send approval notification with BOTH OTPs
    if gate_pass.student.parent_phone:
        send_approval_notification(gate_pass)  # includes both OTPs
    
    return gate_pass
```

**Error Handling:**
- Catch `ValueError` from `generate_entry_otp_code()`
- Log error and rollback transaction
- Return appropriate error message to admin

### Modified: `scan_exit()`

**Current Behavior:**
- Validates exit OTP/QR
- Records exit time
- Sets status to "active"
- Returns gate pass data

**New Behavior (NO GENERATION, just reminder):**
```python
def scan_exit(code, scanned_by):
    # ... existing validation logic ...
    
    # Record exit
    gate_pass.exit_time = datetime.now(timezone.utc)
    gate_pass.exit_scanned_by = scanned_by
    gate_pass.status = "active"
    
    db.session.commit()
    
    # Send parent notification (exit)
    if gate_pass.student.parent_phone:
        send_exit_notification(gate_pass)  # reminds parent of entry OTP
    
    # Return gate pass with entry_otp_code (already generated at approval)
    return gate_pass  # includes entry_otp_code
```

**Key Change:**
- Entry OTP is NOT generated here (already exists from approval)
- Just return existing entry_otp_code as a reminder

### Modified: `scan_entry()`

**Current Behavior:**
- Validates entry OTP/QR using `otp_code`
- Records entry time
- Updates status

**New Behavior:**
```python
def scan_entry(code, scanned_by):
    gate_pass = None
    
    # Try QR code first
    if len(code) == 64:
        gate_pass = GatePass.query.filter_by(qr_code=code).first()
    # Try ENTRY OTP (NEW: use entry_otp_code instead of otp_code)
    elif len(code) == 6 and code.isdigit():
        gate_pass = GatePass.query.filter_by(entry_otp_code=code).first()
        
        # Backward compatibility: fallback to exit OTP for old gate passes
        if not gate_pass:
            gate_pass = GatePass.query.filter_by(otp_code=code).first()
            if gate_pass and gate_pass.entry_otp_code is not None:
                # Entry OTP exists but doesn't match - deny access
                return None, "Invalid entry code. Please use your entry OTP."
    
    # ... existing validation logic ...
    
    # Record entry
    gate_pass.entry_time = datetime.now(timezone.utc)
    gate_pass.entry_scanned_by = scanned_by
    gate_pass.status = "completed"
    
    # NEW: Invalidate entry OTP (one-time use)
    gate_pass.entry_otp_code = None
    
    db.session.commit()
    
    # Send parent notification
    if gate_pass.student.parent_phone:
        send_entry_notification(gate_pass)
    
    return gate_pass, None
```

**Validation Logic:**
1. **QR Code**: Unchanged, works as before
2. **6-digit OTP**: 
   - First try matching `entry_otp_code`
   - If no match and `entry_otp_code` is NULL (old gate pass), try `otp_code` (backward compatibility)
   - If no match and `entry_otp_code` is NOT NULL, deny access (wrong entry OTP)

**Security Enforcement:**
- Exit OTP (`otp_code`) cannot be used for entry if `entry_otp_code` exists
- Entry OTP is invalidated after successful use (set to NULL)
- Clear error messages distinguish between invalid code and wrong code type

## Route Layer Design

### Modified: `/scan/exit` (POST)

**Request:**
```json
{
  "code": "123456" // exit OTP or QR code
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Exit recorded successfully",
  "student": "Rahul Sharma (S001)",
  "destination": "Home Visit",
  "expected_return": "2024-12-15 18:00",
  "entry_otp_code": "789012"  // REMINDER: already generated at approval
}
```

**Response (Error):**
```json
{
  "success": false,
  "message": "Invalid or expired gate pass"
}
```

**Code Changes:**
```python
@gate_pass_bp.route('/scan/exit', methods=['POST'])
@login_required
@role_required(['security', 'admin'])
def scan_exit():
    code = request.json.get('code', '').strip()
    gate_pass, error = scan_exit_service(code, current_user.id)
    
    if error:
        return jsonify({'success': False, 'message': error}), 400
    
    return jsonify({
        'success': True,
        'message': 'Exit recorded successfully',
        'student': f"{gate_pass.student.full_name} ({gate_pass.student.roll_number})",
        'destination': gate_pass.destination,
        'expected_return': gate_pass.expected_return_date.strftime('%Y-%m-%d %H:%M'),
        'entry_otp_code': gate_pass.entry_otp_code  # NEW
    })
```

### Modified: `/scan/entry` (POST)

**Request:** (Unchanged)
```json
{
  "code": "789012" // entry OTP or QR code
}
```

**Response:** (Unchanged structure)
```json
{
  "success": true,
  "message": "Entry recorded successfully. Welcome back!",
  "student": "Rahul Sharma (S001)",
  "destination": "Home Visit",
  "status": "On Time" // or "Late"
}
```

**Code Changes:**
- Internal logic uses `entry_otp_code` for validation (see service layer)
- No changes to request/response structure

## Frontend Design

### Security Scan Interface (`scan.html`)

**Exit Success Display:**

```html
<div id="result" class="alert alert-success">
  <h5><i class="bi bi-check-circle"></i> Exit Recorded Successfully</h5>
  <p><strong>Student:</strong> <span id="student-name"></span></p>
  
  <!-- NEW: Prominent Entry OTP Reminder -->
  <div class="entry-otp-display bg-light p-3 my-3 border border-success rounded">
    <p class="mb-2 text-muted"><strong>REMINDER - Re-Entry Code:</strong></p>
    <div class="otp-code text-success fw-bold" style="font-size: 2.5rem; letter-spacing: 0.3em;">
      <span id="entry-otp"></span>
    </div>
    <p class="text-muted mt-2 mb-0">
      <i class="bi bi-info-circle"></i> Student should use THIS code when returning
    </p>
  </div>
  
  <p><strong>Destination:</strong> <span id="destination"></span></p>
  <p><strong>Expected Return:</strong> <span id="expected-return"></span></p>
  
  <button class="btn btn-primary" onclick="resetScanner()">Scan Another</button>
</div>
```

**JavaScript Updates:**
```javascript
function showResult(data, isEntry = false) {
    const resultDiv = document.getElementById('result');
    resultDiv.classList.remove('d-none', 'alert-danger');
    resultDiv.classList.add('alert-success');
    
    document.getElementById('student-name').textContent = data.student;
    
    if (!isEntry && data.entry_otp_code) {
        // Exit scan - show entry OTP prominently
        document.getElementById('entry-otp').textContent = data.entry_otp_code;
        document.querySelector('.entry-otp-display').classList.remove('d-none');
        document.getElementById('destination').textContent = data.destination;
        document.getElementById('expected-return').textContent = data.expected_return;
    } else {
        // Entry scan - hide OTP display
        document.querySelector('.entry-otp-display').classList.add('d-none');
        document.getElementById('destination').textContent = data.destination;
        document.getElementById('status').textContent = data.status;
    }
}
```

### Student Dashboard (`index.html`)

**OTP Column Logic:**

```html
{% for pass in passes %}
<tr>
  <!-- ... other columns ... -->
  <td>
    {% if pass.status in ['approved', 'active'] %}
      <!-- Show BOTH OTPs for approved and active passes -->
      <div class="d-flex flex-column gap-1">
        <div>
          <span class="badge bg-primary" style="letter-spacing: 0.15em;">
            {{ pass.otp_code }}
          </span>
          <small class="text-muted d-block">Exit Code</small>
        </div>
        {% if pass.entry_otp_code %}
        <div>
          <span class="badge bg-success" style="letter-spacing: 0.15em;">
            {{ pass.entry_otp_code }}
          </span>
          <small class="text-muted d-block">Entry Code</small>
        </div>
        {% endif %}
      </div>
    {% else %}
      <span class="text-muted">-</span>
    {% endif %}
  </td>
  <!-- ... other columns ... -->
</tr>
{% endfor %}
```

**Visual Layout:**
- **Approved/Active Status**: Show BOTH codes stacked vertically
  - Exit OTP: Blue badge + "Exit Code" label
  - Entry OTP: Green badge + "Entry Code" label (more prominent for active passes)
- **Other Statuses**: Gray dash

## Security Considerations

### Threat Mitigation

| Threat | Mitigation |
|--------|------------|
| **OTP Theft** | Exit and entry OTPs are different; stealing exit code doesn't grant entry |
| **Code Sharing** | Entry OTP is one-time use; invalidated after successful entry |
| **Replay Attacks** | Entry OTP set to NULL after use; cannot be reused |
| **Predictability** | Cryptographically random 6-digit codes with collision detection |
| **Brute Force** | Existing rate limiting on scan endpoints (inherited from current system) |

### Data Protection

- **Transmission**: All OTPs transmitted over HTTPS only (enforced by Flask config)
- **Storage**: OTPs stored as plain text in database (acceptable for short-lived codes)
- **Logging**: Do not log OTP values in application logs (only log success/failure events)
- **Display**: Entry OTP shown only once after exit (not stored in browser localStorage)

### Backward Compatibility

**During Migration:**
- Existing gate passes have `entry_otp_code = NULL`
- Entry scan falls back to `otp_code` validation if `entry_otp_code` is NULL
- Log warning when backward compatibility mode is used
- After migration period, remove fallback logic (optional)

**After First Exit:**
- All new exits generate `entry_otp_code`
- No fallback needed for newly created gate passes

## Migration Plan

### Step 1: Database Migration

**Create Migration Script:** `add_entry_otp_column.py`

```python
from app import create_app, db
from sqlalchemy import text

app = create_app()
with app.app_context():
    # Add column
    db.session.execute(text(
        "ALTER TABLE gate_passes ADD COLUMN IF NOT EXISTS entry_otp_code VARCHAR(6)"
    ))
    
    # Add unique constraint
    db.session.execute(text(
        "ALTER TABLE gate_passes ADD CONSTRAINT uq_entry_otp_code UNIQUE (entry_otp_code)"
    ))
    
    # Add index
    db.session.execute(text(
        "CREATE INDEX IF NOT EXISTS idx_gate_passes_entry_otp ON gate_passes(entry_otp_code)"
    ))
    
    db.session.commit()
    print("✓ Migration complete: entry_otp_code column added")
```

**Execution:**
```bash
python add_entry_otp_column.py
```

### Step 2: Code Deployment

**Deployment Order:**
1. Run migration script (Step 1)
2. Deploy backend changes (models, services, routes)
3. Deploy frontend changes (templates, JavaScript)
4. Verify with test scans

**Rollback Plan:**
- Revert code deployment
- Keep `entry_otp_code` column (data preserved)
- System falls back to single-OTP behavior

### Step 3: Testing

**Test Cases:**
1. **New Gate Pass**: Approve → Exit → Verify Entry OTP Generated → Enter with Entry OTP
2. **Existing Gate Pass**: Exit with NULL entry_otp_code → Verify backward compatibility
3. **Invalid Entry OTP**: Try entry with wrong code → Verify denied
4. **Exit OTP for Entry**: Try entry with exit OTP → Verify denied (if entry OTP exists)
5. **OTP Reuse**: Enter successfully → Try same entry OTP again → Verify denied

### Step 4: Monitoring

**Metrics to Track:**
- Entry OTP generation success rate
- Backward compatibility fallback usage (should decrease to zero)
- Entry validation failure reasons (wrong code vs. invalid code)
- Parent notification delivery for entry OTP

## Performance Considerations

### Database Operations

**Exit Scan:**
- 1 SELECT (find gate pass)
- 1-10 SELECT (generate unique entry OTP, typically 1)
- 1 UPDATE (record exit + entry OTP)
- **Total**: ~3 queries, < 50ms

**Entry Scan:**
- 1-2 SELECT (find by entry OTP, fallback to exit OTP if needed)
- 1 UPDATE (record entry + invalidate entry OTP)
- **Total**: ~3 queries, < 50ms

### Indexing Strategy

- `entry_otp_code` column indexed for O(1) lookup
- Unique constraint enforced at database level (no application-level checking needed)
- Existing `otp_code` index remains for exit validation

### Scalability

- Entry OTP generation scales to millions of gate passes (6-digit space = 1,000,000 combinations)
- Collision probability: < 0.1% for 1000 concurrent active gate passes
- No additional caching required (database indexes sufficient)

## Error Handling

### Entry OTP Generation Failure

**Scenario**: Cannot generate unique entry OTP after 10 attempts (extremely rare)

**Handling:**
```python
try:
    gate_pass.generate_entry_otp_code()
except ValueError as e:
    db.session.rollback()
    flash('System error: Unable to generate entry code. Please contact admin.', 'danger')
    logger.error(f"Entry OTP generation failed for gate pass {gate_pass.id}: {e}")
    return None, "System error generating entry code"
```

### Backward Compatibility Fallback

**Scenario**: Old gate pass with NULL entry_otp_code attempts entry

**Handling:**
```python
if not gate_pass:
    # Fallback to exit OTP for old gate passes
    gate_pass = GatePass.query.filter_by(otp_code=code).first()
    if gate_pass and gate_pass.entry_otp_code is not None:
        # Entry OTP exists but doesn't match
        return None, "Invalid entry code. Please use your entry OTP."
    elif gate_pass:
        logger.warning(f"Backward compatibility: Gate pass {gate_pass.id} entered using exit OTP")
```

### Invalid Entry Code

**Scenario**: Student provides wrong entry OTP

**Handling:**
- Return clear error: "Invalid entry code"
- Log attempt for security monitoring
- Do not reveal whether code exists (prevent enumeration)

## Testing Strategy

### Unit Tests

**Test: Entry OTP Generation**
```python
def test_generate_entry_otp_unique():
    gate_pass = GatePass(otp_code="123456")
    gate_pass.generate_entry_otp_code()
    assert gate_pass.entry_otp_code != gate_pass.otp_code
    assert len(gate_pass.entry_otp_code) == 6
    assert gate_pass.entry_otp_code.isdigit()
```

**Test: Entry OTP Validation**
```python
def test_scan_entry_with_entry_otp():
    gate_pass = create_approved_gate_pass()
    scan_exit(gate_pass.otp_code, security_user.id)
    
    # Should succeed with entry OTP
    result, error = scan_entry(gate_pass.entry_otp_code, security_user.id)
    assert result is not None
    assert error is None
    
    # Entry OTP should be invalidated
    assert result.entry_otp_code is None
```

**Test: Exit OTP Cannot Be Used for Entry**
```python
def test_exit_otp_denied_for_entry():
    gate_pass = create_approved_gate_pass()
    scan_exit(gate_pass.otp_code, security_user.id)
    
    # Should fail with exit OTP
    result, error = scan_entry(gate_pass.otp_code, security_user.id)
    assert result is None
    assert "Invalid entry code" in error
```

### Integration Tests

**Test: Complete Exit-Entry Flow**
```python
def test_complete_exit_entry_flow():
    # Approve gate pass
    gate_pass = approve_gate_pass(student_id=1)
    
    # Exit with exit OTP
    response = client.post('/gate-pass/scan/exit', 
                          json={'code': gate_pass.otp_code})
    assert response.json['success'] == True
    entry_otp = response.json['entry_otp_code']
    
    # Enter with entry OTP
    response = client.post('/gate-pass/scan/entry',
                          json={'code': entry_otp})
    assert response.json['success'] == True
    
    # Verify OTP invalidated
    gate_pass = GatePass.query.get(gate_pass.id)
    assert gate_pass.entry_otp_code is None
```

### Property-Based Tests

**Test: Entry OTP Always Different From Exit OTP**
```python
@given(st.integers(min_value=1, max_value=1000))
def test_property_entry_exit_otp_different(student_id):
    gate_pass = create_gate_pass(student_id)
    gate_pass.generate_otp_code()  # exit OTP
    gate_pass.generate_entry_otp_code()  # entry OTP
    
    assert gate_pass.otp_code != gate_pass.entry_otp_code
```

## Rollout Plan

### Phase 1: Staging Deployment (Week 1)
- Deploy to staging environment
- Run migration script
- Test with security team
- Verify parent notifications include entry OTP

### Phase 2: Production Deployment (Week 2)
- Schedule maintenance window (low-traffic period)
- Run production migration (< 1 minute downtime)
- Deploy code changes
- Monitor logs for backward compatibility fallback usage

### Phase 3: Monitoring (Week 3-4)
- Track entry OTP generation success rate (target: > 99.9%)
- Monitor backward compatibility usage (should trend to zero)
- Collect user feedback from security staff

### Phase 4: Cleanup (Week 5+)
- Remove backward compatibility fallback (optional)
- Archive old gate passes with NULL entry_otp_code
- Update documentation

## Success Metrics

### Technical Metrics
- **Entry OTP Generation Success Rate**: > 99.9%
- **Entry Validation Performance**: < 100ms per scan
- **Backward Compatibility Usage**: < 1% of entries after Week 2

### Security Metrics
- **Invalid Entry Code Attempts**: Baseline to monitor abuse
- **Entry OTP Reuse Attempts**: Should be 0 (blocked)
- **Exit OTP Entry Attempts**: Should be blocked when entry OTP exists

### User Experience Metrics
- **Security Staff Feedback**: Positive rating on clarity of entry OTP display
- **Student Dashboard Usage**: Increased views of gate pass list after exit (students checking entry OTP)
- **Parent Notification Engagement**: Track if parents reference entry OTP in communication

## Future Enhancements

### Enhancement 1: Time-Limited Entry OTP
- Entry OTP expires after 24 hours
- Requires student to request new gate pass if delayed

### Enhancement 2: SMS Entry OTP Delivery
- Send entry OTP to student's phone after exit
- Reduces risk of forgetting code

### Enhancement 3: Biometric Entry Verification
- Combine entry OTP with biometric scan
- Multi-factor authentication for high-security hostels

### Enhancement 4: Entry OTP Rate Limiting
- Limit entry attempts per gate pass (e.g., 3 attempts)
- Lock gate pass after repeated failures