# Requirements Document

## Introduction

This feature enhances the hostel gate pass system by implementing a secure two-OTP system and displaying the entry OTP code to students immediately after they successfully exit. 

### Security Issue with Current System

The current system uses a SINGLE OTP for both exit and entry verification. This creates significant security risks:
- **OTP Theft**: Students could share or copy the OTP between exit and entry
- **Unauthorized Entry**: Anyone with the exit code could gain unauthorized entry
- **Code Sharing**: Students could allow others to enter using their exit OTP
- **No Identity Verification**: No way to verify the same person is returning

### Proposed Solution

Implement a **two-OTP security model with on-demand entry code generation**:
1. **Exit OTP** (`otp_code`): Generated at approval, used when student exits the hostel (existing field)
2. **Entry OTP** (`entry_otp_code`): Generated ON-DEMAND when student clicks "I'm at Gate" button, used for re-entry

**Flow**:
- Gate pass approved → Student gets Exit OTP
- Student exits → Status becomes "active"
- **When student returns and is at gate** → Student clicks "I'm at Gate" button → NEW Entry OTP generated → Sent to student's phone/displayed
- Student provides Entry OTP to security → Entry granted

This approach is highly secure because the entry OTP is only generated when the student is physically ready to enter, preventing unauthorized use of pre-known codes. The student controls when the entry OTP is generated, making it time-sensitive and difficult for others to abuse.

## Glossary

- **Security_Scanner**: The security guard interface at the gate used to scan QR codes or enter OTP codes
- **Student**: A hostel resident who requests and uses gate passes
- **Exit_OTP**: A 6-digit numeric code generated when a gate pass is approved, used ONLY for exit verification (stored in `otp_code` field)
- **Entry_OTP**: A 6-digit numeric code generated ON-DEMAND when student clicks "I'm at Gate" button, used ONLY for entry verification (stored in `entry_otp_code` field)
- **Gate_Pass**: An approved permission record allowing a student to exit and re-enter the hostel
- **Im_At_Gate_Button**: UI button on student dashboard for active gate passes that triggers entry OTP generation
- **Entry_OTP_Display**: The UI component showing the entry OTP after "I'm at Gate" button is clicked

## Requirements

### Requirement 1: Add Entry OTP Field to GatePass Model

**User Story:** As a developer, I want to store separate exit and entry OTPs, so that the system can enforce two-factor verification.

#### Acceptance Criteria

1. THE GatePass model SHALL add a new column `entry_otp_code` of type String(6)
2. THE `entry_otp_code` field SHALL be nullable (NULL until exit occurs)
3. THE `entry_otp_code` field SHALL have a unique constraint
4. THE `entry_otp_code` field SHALL have a database index for fast lookup
5. THE existing `otp_code` field SHALL remain unchanged and continue to be used for exit verification
6. A database migration script SHALL be created to add the `entry_otp_code` column to existing installations

### Requirement 2: Generate Entry OTP On-Demand via "I'm at Gate" Button

**User Story:** As a student, I want to generate my entry OTP only when I'm ready to enter, so that the code cannot be misused by others before I arrive.

#### Acceptance Criteria

1. WHEN a gate pass has status "active" (student has exited), THE student dashboard SHALL display an "I'm at Gate" button
2. WHEN the student clicks "I'm at Gate", THE system SHALL generate a new 6-digit random entry OTP
3. THE entry OTP SHALL be unique (not matching any existing entry_otp_code in the database)
4. THE entry OTP SHALL be different from the exit OTP (otp_code)
5. THE generation algorithm SHALL retry if a duplicate is detected (collision handling)
6. THE entry OTP SHALL be stored in `gate_pass.entry_otp_code`
7. THE entry OTP SHALL be sent to student's phone via SMS/WhatsApp
8. THE entry OTP SHALL be displayed on the student dashboard immediately after generation
9. THE "I'm at Gate" button SHALL be disabled after entry OTP is generated (prevent multiple generations)
10. THE system SHALL log entry OTP generation events for audit

### Requirement 3: Display "I'm at Gate" Button on Active Gate Pass View

**User Story:** As a student, I want to see an "I'm at Gate" button when viewing my active gate pass, so that I can generate my entry OTP when I arrive back at the hostel.

#### Acceptance Criteria

1. WHEN viewing gate pass detail page (view.html) AND status is "active" AND entry_otp_code is NULL, THE page SHALL display an "I'm at Gate" button
2. THE button SHALL be placed in the main card where the OTP code is displayed
3. THE button SHALL be prominently styled (e.g., success color, large size)
4. THE button SHALL include icon indicating gate/entry (e.g., bi-door-open or bi-key-fill)
5. WHEN clicked, THE button SHALL trigger an AJAX request to generate entry OTP
6. WHILE waiting for OTP generation, THE button SHALL show loading spinner and be disabled
7. AFTER OTP is generated, THE button SHALL be replaced with the entry OTP display in the same location
8. THE button SHALL NOT be shown if entry_otp_code already exists (already generated)
9. THE student dashboard list view SHALL also show appropriate status (button or OTP) in the Code column

### Requirement 4: Display Entry OTP After Generation

**User Story:** As a student, I want to clearly see my entry OTP after I click "I'm at Gate", so that I can provide it to security for entry.

#### Acceptance Criteria

1. AFTER entry OTP is generated, THE student dashboard SHALL replace the "I'm at Gate" button with entry OTP display
2. THE Entry_OTP_Display SHALL show the 6-digit entry OTP in large, readable text (2rem+)
3. THE Entry_OTP_Display SHALL use letter-spacing for improved readability (0.2-0.3em)
4. THE Entry_OTP_Display SHALL use success color (green) styling
5. THE display SHALL include label: "Your Entry Code" or similar
6. THE display SHALL include explanatory text: "Show this code to security at the gate"
7. THE entry OTP SHALL remain visible until used for entry

### Requirement 5: Backend API for Entry OTP Generation

**User Story:** As a developer, I want a secure API endpoint for generating entry OTPs, so that students can request them when needed.

#### Acceptance Criteria

1. THE system SHALL provide a POST endpoint `/gate-pass/generate-entry-otp/<gate_pass_id>`
2. THE endpoint SHALL require authentication (student must be logged in)
3. THE endpoint SHALL verify the gate pass belongs to the logged-in student
4. THE endpoint SHALL only allow generation if status is "active" (student has exited)
5. THE endpoint SHALL only allow generation if entry_otp_code is NULL (not already generated)
6. THE endpoint SHALL call gate_pass.generate_entry_otp_code() to create the OTP
7. THE endpoint SHALL send entry OTP to student's phone via SMS/WhatsApp
8. THE endpoint SHALL return the entry OTP in JSON response
9. THE endpoint SHALL return appropriate error messages for invalid states
10. THE endpoint SHALL log all generation attempts (success and failure)

### Requirement 6: Frontend "I'm at Gate" Button Integration

**User Story:** As a student, I want a smooth experience clicking "I'm at Gate" and receiving my entry OTP, so that I can quickly enter the hostel.

#### Acceptance Criteria

1. THE gate pass detail view (view.html) SHALL include JavaScript to handle "I'm at Gate" button clicks
2. WHEN clicked, THE JavaScript SHALL send POST request to `/gate-pass/generate-entry-otp/<id>`
3. WHILE waiting, THE button SHALL show loading spinner and be disabled
4. ON success, THE button SHALL be replaced with entry OTP display in the same card location (animated transition)
5. ON error, THE system SHALL show error message in alert/toast
6. THE entry OTP display SHALL be prominently formatted (large font size like in screenshot: ~3rem, letter-spacing, green color)
7. THE display SHALL include explanatory text: "Say this code at the gate" (matching the exit OTP format)
8. THE display SHALL optionally include "Or scan QR code" alternative
9. THE student dashboard list SHALL also update to show the generated entry OTP

### Requirement 7: Update Entry Scan to Use Entry OTP

**User Story:** As a security system, I want to validate entry using the entry OTP (not exit OTP), so that exit codes cannot be reused for unauthorized entry.

#### Acceptance Criteria

1. WHEN a student attempts entry via 6-digit OTP, THE scan_entry() function SHALL validate against gate_pass.entry_otp_code (NOT gate_pass.otp_code)
2. IF the provided OTP matches entry_otp_code, THEN entry SHALL be granted
3. IF the provided OTP matches otp_code (exit OTP) but NOT entry_otp_code, THEN entry SHALL be DENIED with message "Invalid entry code"
4. THE scan_entry() function SHALL continue to support QR code entry (unchanged)
5. WHEN entry is granted, THE system SHALL clear or invalidate the entry_otp_code to prevent reuse (one-time use)
6. THE entry scan success response SHALL NOT display the entry OTP code (as it has been consumed)

### Requirement 8: Entry OTP One-Time Use

**User Story:** As a security system, I want to invalidate the entry OTP after successful entry, so that it cannot be reused for multiple entries.

#### Acceptance Criteria

1. WHEN scan_entry() successfully records an entry, THE system SHALL set gate_pass.entry_otp_code to NULL
2. AFTER entry_otp_code is set to NULL, subsequent entry attempts with that OTP SHALL fail
3. IF a student attempts entry multiple times (gate pass allows multiple exits/entries per user story), THE system SHALL generate a NEW entry OTP on next exit
4. THE one-time use behavior SHALL apply only to OTP entry, not QR code entry (QR can be used multiple times if business rules allow)

### Requirement 9: Display Appropriate OTP/Button on Student Dashboard

**User Story:** As a student, I want to see the right information based on my gate pass status, so that I know what action to take.

#### Acceptance Criteria

1. WHEN gate pass status is "approved", THE dashboard SHALL display exit OTP with label "Exit Code"
2. WHEN gate pass status is "active" AND entry_otp_code is NULL, THE dashboard SHALL display "I'm at Gate" button
3. WHEN gate pass status is "active" AND entry_otp_code exists, THE dashboard SHALL display entry OTP with label "Entry Code"
4. WHEN gate pass status is "pending", "rejected", "completed", "cancelled", or "overdue", THE Code column SHALL display a dash (-)
5. THE exit OTP SHALL use blue badge styling
6. THE entry OTP SHALL use green badge styling
7. THE "I'm at Gate" button SHALL use primary/success button styling
8. ALL OTPs SHALL use letter-spacing between 0.1em and 0.2em for readability

### Requirement 10: Backward Compatibility During Migration

**User Story:** As a system administrator, I want the migration to be safe for existing gate passes, so that active passes continue to work during deployment.

#### Acceptance Criteria

1. WHEN the entry_otp_code column is added, existing gate passes SHALL have entry_otp_code = NULL
2. IF a gate pass with entry_otp_code = NULL attempts entry via OTP, THE system SHALL fall back to validating against otp_code (backward compatibility mode)
3. THE backward compatibility mode SHALL log a warning message for monitoring
4. AFTER migration, all NEW exits SHALL generate entry_otp_code (no backward compatibility needed)
5. THE system SHALL continue to function normally for gate passes that have not yet been exited

## Correctness Properties

### Property 1: Entry OTP Uniqueness

**Specification:** For all gate passes in the database, entry_otp_code values SHALL be unique (no two gate passes share the same entry OTP).

**Test Strategy:** Property-based test that generates multiple gate passes and verifies entry_otp_code uniqueness constraint is enforced.

### Property 2: Entry OTP Different From Exit OTP

**Specification:** For any gate pass, entry_otp_code SHALL NOT equal otp_code (exit and entry codes must be different).

**Test Strategy:** Property-based test that verifies gate_pass.entry_otp_code != gate_pass.otp_code after exit scan.

### Property 3: Entry OTP Generation On-Demand Only

**Specification:** Entry OTP SHALL only be generated when student explicitly requests it via "I'm at Gate" button (not automatically at approval or exit).

**Test Strategy:** Property-based test that verifies entry_otp_code remains NULL after approval and after exit, and only gets populated when generate endpoint is called.

### Property 4: Entry OTP Validation

**Specification:** Entry scan with OTP SHALL succeed if and only if the provided OTP matches the gate_pass.entry_otp_code.

**Test Strategy:** Property-based test that attempts entry with various OTPs (correct, incorrect, exit OTP) and verifies only entry_otp_code grants access.

### Property 5: Entry OTP One-Time Use

**Specification:** After successful entry via OTP, the entry_otp_code SHALL be invalidated (set to NULL), and subsequent entry attempts with the same OTP SHALL fail.

**Test Strategy:** Property-based test that performs entry, then attempts re-entry with the same OTP, verifying the second attempt fails.

### Property 6: Exit OTP Cannot Be Used for Entry

**Specification:** For any gate pass with entry_otp_code set, attempting entry with otp_code (exit OTP) SHALL fail.

**Test Strategy:** Property-based test that attempts entry using the exit OTP after a successful exit, verifying access is denied.

## Non-Functional Requirements

### Performance
- Entry OTP generation SHALL complete within 100ms
- Entry OTP lookup SHALL use database index for O(1) performance
- Migration script SHALL add entry_otp_code column without table locking (use ADD COLUMN IF NOT EXISTS or equivalent)

### Security
- Entry OTP SHALL be cryptographically random (not predictable)
- Entry OTP SHALL be transmitted over HTTPS only
- Entry OTP SHALL be invalidated after use (one-time use)
- Exit OTP and Entry OTP SHALL never be the same value

### Usability
- Entry OTP display SHALL be readable from 2 meters distance
- Entry OTP display SHALL remain visible for at least 10 seconds or until dismissed
- Student dashboard SHALL clearly indicate which OTP is currently active (exit vs entry)

### Reliability
- Entry OTP generation SHALL handle collision detection (retry on duplicate)
- System SHALL gracefully handle NULL entry_otp_code during migration period
- Entry OTP validation SHALL fail safely (deny access on error)