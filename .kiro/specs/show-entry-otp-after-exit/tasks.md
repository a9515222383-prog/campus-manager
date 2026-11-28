# Tasks

## Task 1: Add entry_otp_code column to GatePass model
**Status**: pending
**Assignee**: unassigned
**Description**: Add the entry_otp_code database column to the GatePass model to store the entry verification code that is generated when a gate pass is approved.

**Acceptance Criteria**:
- GatePass model has entry_otp_code column (String(6), unique, indexed, nullable)
- Column has unique constraint to prevent duplicate entry OTPs
- Column has database index for fast lookup during entry validation
- generate_entry_otp_code() method added to GatePass model
- Method ensures entry OTP is different from exit OTP (otp_code)
- Method handles collision detection with retry logic (max 10 attempts)

**Files to Modify**:
- app/models/gate_pass.py

---

## Task 2: Create database migration script
**Status**: pending
**Assignee**: unassigned
**Description**: Create a migration script to add the entry_otp_code column to existing gate_passes table in production databases.

**Acceptance Criteria**:
- Migration script adds entry_otp_code column with proper constraints
- Script creates unique constraint on entry_otp_code
- Script creates index on entry_otp_code for performance
- Script uses IF NOT EXISTS to be idempotent (safe to run multiple times)
- Script includes rollback instructions in comments
- Script prints success message after completion

**Files to Create**:
- add_entry_otp_column.py (root directory)

---

## Task 3: Update approve_gate_pass() to generate both OTPs
**Status**: pending
**Assignee**: unassigned
**Description**: Modify the gate pass approval function to generate BOTH exit OTP and entry OTP when a gate pass is approved by admin/security.

**Acceptance Criteria**:
- approve_gate_pass() generates otp_code (exit OTP) - existing behavior
- approve_gate_pass() calls gate_pass.generate_entry_otp_code() during approval
- Entry OTP generation happens before db.session.commit()
- Function only commits if BOTH OTPs generated successfully
- Error handling for entry OTP generation failures (ValueError)
- Transaction rollback on entry OTP generation failure
- Log entry OTP generation for monitoring (log event, not OTP value)

**Files to Modify**:
- app/admin/services.py (or app/gate_pass/services.py)

---

## Task 4: Update scan_exit() to return entry OTP reminder
**Status**: pending
**Assignee**: unassigned
**Description**: Modify the scan_exit() service function to return the existing entry OTP (generated at approval) as a reminder to display to the student.

**Acceptance Criteria**:
- scan_exit() does NOT generate new entry OTP (already exists from approval)
- Function returns complete gate_pass object including entry_otp_code
- Exit response includes entry_otp_code for display purposes
- Log warning if entry_otp_code is NULL (should not happen, but handle gracefully)
- QR code exit continues to work unchanged

**Files to Modify**:
- app/gate_pass/services.py

---

## Task 5: Update scan_entry() to validate entry OTP
**Status**: pending
**Assignee**: unassigned
**Description**: Modify the scan_entry() service function to validate using entry_otp_code instead of otp_code, with backward compatibility for existing gate passes.

**Acceptance Criteria**:
- scan_entry() validates 6-digit OTP against entry_otp_code (not otp_code)
- Backward compatibility: fallback to otp_code if entry_otp_code is NULL
- Deny entry if exit OTP provided but entry_otp_code exists (prevent exit OTP reuse)
- Clear error message: "Invalid entry code. Please use your entry OTP."
- Entry OTP invalidated after successful entry (set to NULL)
- Log backward compatibility usage with warning level
- QR code entry continues to work unchanged

**Files to Modify**:
- app/gate_pass/services.py

---

## Task 6: Update /scan/exit route to return entry OTP
**Status**: pending
**Assignee**: unassigned
**Description**: Modify the /scan/exit route to include entry_otp_code in the JSON response for frontend display as a reminder.

**Acceptance Criteria**:
- Response includes entry_otp_code field with 6-digit code (already generated at approval)
- Response maintains all existing fields (success, message, student, destination, expected_return)
- Error response structure unchanged
- Exit OTP (otp_code) not exposed in response (only entry OTP reminder)
- HTTP status codes remain unchanged (200 for success, 400 for errors)

**Files to Modify**:
- app/gate_pass/routes.py

---

## Task 7: Update security scan interface to display entry OTP reminder
**Status**: pending
**Assignee**: unassigned
**Description**: Modify the security scan template to display a REMINDER of the entry OTP after successful exit scan.

**Acceptance Criteria**:
- Entry OTP displayed in large text (2.5rem font size)
- Entry OTP uses letter-spacing (0.3em) for readability
- Entry OTP shown in success-styled alert/card (green border/background)
- Clear label: "REMINDER - Re-Entry Code" or similar
- Explanatory text: "Student should use THIS code when returning"
- Entry OTP display includes icon (e.g., bi-key or bi-info-circle)
- Entry OTP display hidden during entry scans (only shown for exits)
- JavaScript showResult() function updated to handle entry_otp_code

**Files to Modify**:
- app/templates/gate_pass/security/scan.html

---

## Task 8: Update student dashboard to show BOTH OTPs
**Status**: pending
**Assignee**: unassigned
**Description**: Modify the student gate pass dashboard to display BOTH exit OTP and entry OTP for approved and active gate passes.

**Acceptance Criteria**:
- Status "approved" or "active": Display BOTH exit and entry OTPs stacked vertically
- Exit OTP displayed with blue badge and "Exit Code" label
- Entry OTP displayed with green badge and "Entry Code" label
- Other statuses: Display dash (-) with gray text
- OTP badges use letter-spacing (0.15em) for readability
- Visual distinction between exit and entry OTPs (color + label)
- Null entry_otp_code handled gracefully (show only exit OTP if entry is NULL)

**Files to Modify**:
- app/templates/gate_pass/student/index.html

---

## Task 9: Update notifications to include both OTPs
**Status**: pending
**Assignee**: unassigned
**Description**: Modify approval and exit notifications sent to parents to include appropriate OTP information.

**Acceptance Criteria**:
- Approval notification includes BOTH exit and entry OTPs with clear labels
- Exit notification reminds parent of entry OTP (not exit OTP)
- Message clearly states "Exit Code: XXXXXX" and "Entry Code: YYYYYY"
- Message explains student needs entry code to return
- Notification only sent if OTPs successfully generated
- Error handling if entry_otp_code is NULL (should not happen, but handle gracefully)
- Entry notification (on return) does not expose OTP (no longer needed)

**Files to Modify**:
- app/services/sms_service.py
- app/services/whatsapp_service.py

---

## Task 10: Add unit tests for entry OTP generation
**Status**: pending
**Assignee**: unassigned
**Description**: Create unit tests to verify entry OTP generation logic during approval and uniqueness constraints.

**Acceptance Criteria**:
- Test: entry OTP is 6 digits
- Test: entry OTP is different from exit OTP
- Test: entry OTP is unique (no duplicates in database)
- Test: entry OTP generation handles collisions (retries)
- Test: entry OTP generation raises ValueError after max attempts
- Test: entry OTP generated during approval (not exit)
- All tests pass with >95% code coverage for generate_entry_otp_code()

**Files to Create**:
- tests/test_entry_otp_generation.py

---

## Task 11: Add integration tests for approval and exit-entry flow
**Status**: pending
**Assignee**: unassigned
**Description**: Create integration tests to verify complete flow from approval through exit to entry with two-OTP system.

**Acceptance Criteria**:
- Test: gate pass approval generates both exit and entry OTPs
- Test: complete flow (approve → exit → entry) succeeds
- Test: entry with exit OTP fails when entry OTP exists
- Test: entry with entry OTP succeeds
- Test: entry OTP invalidated after successful entry
- Test: entry OTP reuse fails (one-time use)
- Test: backward compatibility (NULL entry_otp_code uses exit OTP)
- Test: exit response includes entry_otp_code reminder
- All tests pass with >90% code coverage for approve, scan_exit, and scan_entry

**Files to Create**:
- tests/test_two_otp_approval_flow.py

---

## Task 12: Run database migration
**Status**: pending
**Assignee**: unassigned
**Description**: Execute the migration script to add entry_otp_code column to the database.

**Acceptance Criteria**:
- Migration script executed successfully in development environment
- entry_otp_code column exists in gate_passes table
- Unique constraint on entry_otp_code verified
- Index on entry_otp_code verified (query plan shows index usage)
- Existing gate passes have entry_otp_code = NULL
- No downtime or data loss during migration
- Migration logged and documented

**Files to Execute**:
- add_entry_otp_column.py

---

## Task 13: Manual testing and validation
**Status**: pending
**Assignee**: unassigned
**Description**: Perform end-to-end manual testing to verify two-OTP system works correctly from approval through entry.

**Acceptance Criteria**:
- Test approval: admin approves gate pass, both OTPs generated
- Test student dashboard: both OTPs displayed for approved pass
- Test exit scan: security scan displays entry OTP reminder prominently
- Test with student account: dashboard shows both codes correctly
- Test entry with correct entry OTP: succeeds
- Test entry with wrong entry OTP: fails with clear error
- Test entry with exit OTP: fails with clear error (when entry OTP exists)
- Test parent notification: includes both OTPs at approval, reminds of entry OTP at exit
- Test backward compatibility: old gate pass entry works
- No console errors or JavaScript issues
- Performance acceptable (<2 second scan time)

**Files to Test**:
- All modified files (end-to-end testing)

---

## Task 14: Update documentation
**Status**: pending
**Assignee**: unassigned
**Description**: Update project documentation to reflect two-OTP security model with generation at approval time.

**Acceptance Criteria**:
- README.md updated with two-OTP feature description
- SETUP.md includes migration script execution step
- Security section explains exit vs entry OTP and generation timing (at approval)
- Deployment guide includes migration instructions
- Troubleshooting section covers common entry OTP issues
- API documentation updated with entry_otp_code field
- Clarify that BOTH OTPs are visible to students from approval time

**Files to Modify**:
- README.md
- SETUP.md
- DEPLOYMENT_GUIDE.md (if exists)

---

## Task Dependencies

```
Task 1 (Model) → Task 2 (Migration) → Task 12 (Run Migration)
                ↓
Task 1 → Task 3 (approve_gate_pass) → Task 6 (exit route) → Task 7 (scan UI)
        ↓
Task 1 → Task 4 (scan_exit reminder)
        ↓
Task 1 → Task 5 (scan_entry)
        ↓
Task 1 → Task 8 (dashboard)
        ↓
Task 1 → Task 9 (notifications)

Task 3 + Task 5 → Task 10 (unit tests)
                → Task 11 (integration tests)

Task 7 + Task 8 + Task 9 → Task 13 (manual testing)

Task 13 → Task 14 (documentation)
```

## Execution Order

**Phase 1: Database & Model (Tasks 1-2)**
1. Task 1: Add entry_otp_code column to model
2. Task 2: Create migration script

**Phase 2: Backend Logic (Tasks 3-6)**
3. Task 3: Update approve_gate_pass() to generate both OTPs
4. Task 4: Update scan_exit() to return entry OTP reminder
5. Task 5: Update scan_entry() to validate entry OTP
6. Task 6: Update /scan/exit route to return entry OTP

**Phase 3: Frontend & Notifications (Tasks 7-9)**
7. Task 7: Update security scan interface for entry OTP reminder
8. Task 8: Update student dashboard to show both OTPs
9. Task 9: Update parent notifications

**Phase 4: Testing (Tasks 10-11)**
10. Task 10: Add unit tests
11. Task 11: Add integration tests

**Phase 5: Deployment (Tasks 12-14)**
12. Task 12: Run database migration
13. Task 13: Manual testing and validation
14. Task 14: Update documentation

## Estimated Timeline

- **Phase 1**: 1-2 hours
- **Phase 2**: 3-4 hours
- **Phase 3**: 2-3 hours
- **Phase 4**: 2-3 hours
- **Phase 5**: 1-2 hours

**Total**: 9-14 hours (1-2 days)

## Key Difference from Original Design

**IMPORTANT**: Entry OTP is generated at APPROVAL time (not exit time). This means:
- Students receive BOTH codes when gate pass is approved
- Exit scan serves as a REMINDER of the entry OTP (not generation)
- More user-friendly: students know both codes in advance
- Same security benefits: exit OTP cannot be used for entry