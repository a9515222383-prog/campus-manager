# HostelOS — Smart Hostel Management Platform

**Stage 1 Complete** ✅ Foundation, Authentication & Database Architecture

A secure, scalable hostel management web application for colleges and educational institutions in India.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- pip package manager

### Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create environment file
copy .env.example .env
# Edit .env and set SECRET_KEY

# 3. Initialize database
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# 4. Seed demo data
python scripts/seed.py

# 5. Run development server
python app.py
```

**Default login:** `admin@hostelos.local` / `ChangeMe123!`

---

## ✅ Stage 1: Completed Features

### Core Infrastructure
- ✅ Flask 3.1+ application factory pattern
- ✅ SQLAlchemy ORM with migrations
- ✅ SQLite (dev) / PostgreSQL (prod) support
- ✅ Environment-based configuration
- ✅ CSRF protection & secure sessions
- ✅ Rate limiting
- ✅ Error handling (403, 404, 429, 500)

### Authentication & Security
- ✅ Secure login/logout with bcrypt hashing
- ✅ Password reset via email tokens
- ✅ Account lockout after failed attempts
- ✅ Session management
- ✅ Role-based access control (RBAC)
- ✅ Audit logging
- ✅ Permission system

### Database Models
- ✅ User, Role, Permission with many-to-many relationships
- ✅ Institution, Hostel, Building, Floor, Room, Bed hierarchy
- ✅ Audit logs and system settings
- ✅ Database constraints and indexes
- ✅ Timezone-aware timestamps

### UI/UX
- ✅ Responsive Bootstrap 5 interface
- ✅ Modern sidebar navigation
- ✅ Light/dark theme support
- ✅ Toast notifications
- ✅ Professional dashboard layout
- ✅ Accessible forms with validation

### User Roles
- Super Admin
- Hostel Admin
- Warden
- Security

## ✅ Stage 2: User Management UI (COMPLETED)

### Admin Dashboard
- ✅ Statistics dashboard with real-time data
- ✅ Quick action buttons
- ✅ System statistics (users, hostels, rooms, capacity, occupancy)
- ✅ Permission-gated access control

### User Management
- ✅ Paginated user list (20 per page)
- ✅ Search by email, username, or name
- ✅ Filter by role and status
- ✅ Create users with multi-role assignment
- ✅ Edit user details and roles
- ✅ Toggle user active status
- ✅ Cannot deactivate own account protection
- ✅ Password validation (complexity requirements)
- ✅ Email/username uniqueness validation

### Hostel Management
- ✅ Hostel list with statistics cards
- ✅ Create hostels (name, code, gender, capacity)
- ✅ Hostel detail view with buildings
- ✅ Create buildings with auto-floor generation
- ✅ Building detail view with floor accordion
- ✅ Create rooms with auto-bed generation
- ✅ Room types: standard, deluxe, suite, shared
- ✅ Monthly rent tracking
- ✅ Amenities management

### Roles & Permissions
- ✅ View all system roles
- ✅ Permission list per role
- ✅ User count per role
- ✅ System-defined roles (read-only UI)

### Features
- ✅ Search and filtering across entities
- ✅ Pagination with navigation
- ✅ Breadcrumb navigation
- ✅ Audit logging for all changes
- ✅ CSRF protection on all forms
- ✅ Responsive design
- ✅ Status badges and icons
- ✅ Confirmation modals for destructive actions

**📄 Documentation:** See [STAGE2_COMPLETE.md](STAGE2_COMPLETE.md) for full details

## ✅ Stage 3: Student Profile & Room Management (COMPLETED)

### Student Dashboard
- ✅ Personalized student dashboard
- ✅ Room allocation status display
- ✅ Profile completion tracking
- ✅ Quick actions and statistics
- ✅ Transfer request status

### Student Profile Management
- ✅ Comprehensive profile creation form
- ✅ Personal information (roll number, department, year, course)
- ✅ Contact details and address
- ✅ Emergency contact information
- ✅ Parent/guardian details
- ✅ ID proof and document upload
- ✅ Medical conditions tracking
- ✅ Profile picture upload
- ✅ Blood group selection
- ✅ Edit profile functionality
- ✅ View profile page

### Room Search & Browsing
- ✅ Advanced room search with filters (hostel, room type, rent range)
- ✅ Room listing with availability status
- ✅ Room detail view with amenities
- ✅ Available beds display
- ✅ Real-time availability checking
- ✅ Rent comparison
- ✅ Hostel and building information

### Room Allocation
- ✅ Student self-allocation workflow
- ✅ Bed selection from available options
- ✅ Start and end date specification
- ✅ Transaction safety (prevents double allocation)
- ✅ Automatic bed status update
- ✅ Room occupancy tracking
- ✅ Allocation confirmation
- ✅ Cannot allocate if already has active allocation

### Room Transfer Requests
- ✅ Transfer request creation
- ✅ Reason requirement (minimum 20 chars)
- ✅ Current allocation display
- ✅ Available bed selection
- ✅ Prevent duplicate pending requests
- ✅ Transfer request history
- ✅ Status tracking (pending/approved/rejected/completed)
- ✅ Review notes display
- ✅ Student remains in current room until transfer completes

### Database Models
- ✅ StudentProfile model with comprehensive fields
- ✅ RoomAllocation model with transaction safety
- ✅ RoomTransferRequest model with approval workflow
- ✅ Proper relationships and foreign keys
- ✅ Status tracking with constraints
- ✅ Audit logging integration

### Security & Business Logic
- ✅ Student role requirement decorator
- ✅ Profile-first enforcement
- ✅ Single active allocation constraint
- ✅ Bed availability validation
- ✅ Transaction safety in allocation
- ✅ Automatic occupancy calculation
- ✅ Audit trail for all actions

### UI/UX Features
- ✅ Role-based sidebar navigation
- ✅ Breadcrumb navigation
- ✅ Status badges and icons
- ✅ Responsive card layouts
- ✅ Search filters
- ✅ Empty state messages
- ✅ Confirmation alerts
- ✅ Form validation feedback

**📄 Documentation:** See [STAGE3_COMPLETE.md](STAGE3_COMPLETE.md) for full details

## ✅ Stage 4: Gate Pass & Security (COMPLETED)

### Gate Pass System
- ✅ Student gate pass request creation
- ✅ Purpose selection (home visit, medical, academic, personal, emergency)
- ✅ Departure and return date/time
- ✅ Destination and emergency contact
- ✅ Student remarks field
- ✅ Request cancellation (pending only)

### Approval Workflow
- ✅ Pending requests dashboard for wardens
- ✅ Review interface with approve/reject
- ✅ Review notes for students
- ✅ Automatic QR code generation on approval
- ✅ Email notification ready (hooks in place)

### QR Code System
- ✅ Unique SHA-256 hash generation
- ✅ QR code display on approved passes
- ✅ QR code scanning interface for security
- ✅ Exit scan recording
- ✅ Entry scan recording
- ✅ Real-time scan feedback

### Entry/Exit Tracking
- ✅ Exit time recording with scanner info
- ✅ Entry time recording with scanner info
- ✅ Automatic status updates (approved → active → completed)
- ✅ Actual return time tracking
- ✅ Scanner identification logging

### Overdue Management
- ✅ Automatic overdue detection
- ✅ Overdue dashboard for administrators
- ✅ Expected vs actual return comparison
- ✅ Emergency contact display for overdue
- ✅ Hours overdue calculation
- ✅ Overdue marking service (for cron/scheduler)

### Gate Pass Dashboard
- ✅ Student statistics (total, pending, active, overdue)
- ✅ Recent gate passes list
- ✅ Status badges with color coding
- ✅ Quick actions (view, cancel)

### Security Features
- ✅ Permission-based access control
- ✅ QR code validation
- ✅ Duplicate scan prevention
- ✅ Status validation before scan
- ✅ Audit logging for all actions
- ✅ Gate pass activity timeline

### Admin Features
- ✅ Pending requests view with student info
- ✅ Active passes monitoring
- ✅ Overdue alerts dashboard
- ✅ Student contact information
- ✅ Emergency contact access
- ✅ Comprehensive gate pass details

### Database Models
- ✅ GatePass model with full workflow
- ✅ GatePassLog model for activity tracking
- ✅ Status constraints (7 states)
- ✅ Purpose constraints (5 types)
- ✅ QR code uniqueness
- ✅ Timestamp tracking

### API Endpoints
- ✅ JSON API for scan operations
- ✅ Success/error responses
- ✅ Student information in response
- ✅ Overdue status indication
- ✅ Gate pass history API

### UI/UX
- ✅ Interactive QR scanner interface
- ✅ Real-time scan feedback
- ✅ Timeline visualization
- ✅ Status badges
- ✅ Mobile-responsive design
- ✅ Empty state messages
- ✅ Breadcrumb navigation

**📄 Documentation:** See [STAGE4_COMPLETE.md](STAGE4_COMPLETE.md) for full details

## ✅ Stage 5: Finance & Mess Management (COMPLETED)

### Finance Management
- ✅ Invoice creation with line items
- ✅ Payment recording and tracking
- ✅ Fee structure management
- ✅ Invoice status tracking (pending, paid, partial, overdue, cancelled)
- ✅ Automatic payment number generation
- ✅ Student invoice portal
- ✅ Payment history
- ✅ Balance due calculation
- ✅ Overdue detection (scheduler ready)

### Mess Management
- ✅ Daily menu management
- ✅ Meal-wise attendance tracking (breakfast, lunch, dinner, snacks)
- ✅ Automated monthly bill generation
- ✅ Bill finalization workflow
- ✅ Inventory tracking with reorder alerts
- ✅ Low stock dashboard warnings
- ✅ Student mess bill portal
- ✅ Meal count statistics

### Database Models
- ✅ FeeStructure, Invoice, InvoiceLineItem, Payment (finance)
- ✅ MessMenu, MessAttendance, MessBill, MessInventory (mess)
- ✅ All amounts stored in paise (integer) to avoid floating-point errors
- ✅ Unique constraints and relationships

### UI/UX Features
- ✅ Finance dashboard with statistics
- ✅ Invoice detail view with payment history
- ✅ Mess dashboard with daily menu
- ✅ Student portals for invoices and mess bills
- ✅ Low stock alerts
- ✅ Status badges and icons

**📄 Documentation:** See [STAGE5_COMPLETE.md](STAGE5_COMPLETE.md) for full details

## ✅ Stage 6: Complaints, Sports & Attendance (COMPLETED)

### Complaint Management
- ✅ Student complaint submission
- ✅ Category and priority classification
- ✅ Complaint assignment workflow
- ✅ Status tracking (pending, assigned, in_progress, resolved, closed)
- ✅ Comments with visibility control (public/internal)
- ✅ Resolution tracking with notes
- ✅ Student complaint portal
- ✅ Admin management interface

### Sports Booking
- ✅ Sports facility management
- ✅ Facility booking system
- ✅ Conflict detection and prevention
- ✅ Booking cancellation
- ✅ Student booking portal
- ✅ Admin booking management
- ✅ Availability tracking
- ✅ Duration and capacity management

### Attendance & Announcements
- ✅ Daily attendance tracking model
- ✅ Check-in/check-out time recording
- ✅ Announcement system
- ✅ Priority-based notices
- ✅ Hostel-specific or global announcements
- ✅ Expiration date management

### Database Models
- ✅ Complaint, ComplaintComment
- ✅ SportsFacility, SportsBooking
- ✅ Attendance, Announcement
- ✅ Unique constraints and relationships

### UI/UX Features
- ✅ Student portals (complaints, sports bookings)
- ✅ Admin management dashboards
- ✅ Statistics cards
- ✅ Status badges and priority indicators
- ✅ Conflict prevention feedback

**📄 Documentation:** See [STAGE6_COMPLETE.md](STAGE6_COMPLETE.md) for full details

---
- Student
- Mess Manager
- Sports Manager
- Accountant
- Maintenance Staff
- Parent/Guardian (optional)
- Auditor (optional)

### Testing
- ✅ pytest test suite
- ✅ Authentication tests
- ✅ Permission tests
- ✅ Test fixtures and factories

---

## 📁 Project Structure

```
hostelOS/
├── app.py                   # Entry point
├── config.py                # Config classes (Dev/Test/Prod)
├── requirements.txt
├── .env.example
├── README.md
├── instance/                # SQLite DB (gitignored)
├── migrations/              # Alembic migrations
├── app/
│   ├── __init__.py          # Application factory
│   ├── extensions.py        # Flask extensions
│   ├── models/              # Database models
│   │   ├── user.py          # User, Role, Permission
│   │   ├── hostel.py        # Hostel structure
│   │   ├── audit.py         # Audit logs
│   │   ├── student.py       # Student profiles
│   │   ├── gate_pass.py     # Gate passes
│   │   ├── finance.py       # Finance models
│   │   └── mess.py          # Mess models
│   ├── auth/                # Authentication blueprint
│   ├── admin/               # Admin blueprint
│   ├── students/            # Students blueprint
│   ├── gate_pass/           # Gate pass blueprint
│   ├── finance/             # Finance blueprint
│   ├── mess/                # Mess blueprint
│   ├── main/                # Main blueprint
│   ├── templates/           # Jinja2 templates
│   │   ├── base.html
│   │   ├── auth/
│   │   ├── dashboard/
│   │   ├── admin/
│   │   ├── students/
│   │   ├── gate_pass/
│   │   ├── finance/
│   │   ├── mess/
│   │   ├── partials/
│   │   └── errors/
│   └── static/
│       ├── css/main.css
│       └── js/main.js
├── tests/
│   ├── conftest.py          # Test fixtures
│   └── test_*.py            # Test files
└── scripts/
    └── seed.py              # Demo data script
```

---

## 🔐 Security Features

- **Password Requirements:** Min 8 chars, uppercase, lowercase, digit, special character
- **CSRF Protection:** Enabled on all forms
- **Session Security:** HTTP-only cookies, secure in production
- **Account Lockout:** 5 failed attempts = 15min lockout
- **Audit Logging:** All authentication events logged
- **SQL Injection Prevention:** Parameterized queries
- **XSS Protection:** Template auto-escaping

---

## 🗄️ Database Schema

### Key Tables
- `users` — User accounts with password hashing
- `roles` — System and custom roles
- `permissions` — Granular permissions by module
- `user_roles` — Many-to-many user-role mapping
- `role_permissions` — Many-to-many role-permission mapping
- `institutions` — Educational institutions
- `hostels` — Hostels within institutions
- `buildings` — Buildings within hostels
- `floors` — Floors within buildings
- `rooms` — Rooms with capacity and rent
- `beds` — Individual beds with status
- `student_profiles` — Student information and documents
- `room_allocations` — Bed assignments
- `room_transfer_requests` — Transfer workflow
- `gate_passes` — Gate pass requests and tracking
- `gate_pass_logs` — Activity timeline
- `fee_structures` — Hostel and room type fees
- `invoices` — Student invoices
- `invoice_line_items` — Invoice details
- `payments` — Payment records
- `mess_menus` — Daily menus
- `mess_attendance` — Meal attendance
- `mess_bills` — Monthly mess bills
- `mess_inventory` — Inventory tracking
- `audit_logs` — System audit trail
- `system_settings` — Configurable settings

---

## 🎯 Next Stages (Roadmap)

### Stage 7: Analytics & Reports (2-3 hours) - FINAL STAGE
- Dashboard charts and visualizations
- Report exports (CSV/Excel)
- Analytics for all modules
- Deployment guide
- Final testing

---

## 🧪 Testing

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=app

# Run specific test file
python -m pytest tests/test_auth.py -v
```

---

## 🚢 Deployment

### Production Checklist
1. Set strong `SECRET_KEY` in environment
2. Use PostgreSQL database
3. Set `FLASK_ENV=production`
4. Enable HTTPS
5. Configure email (SMTP)
6. Set up Redis for rate limiting
7. Use Gunicorn/uWSGI
8. Configure reverse proxy (nginx)
9. Enable backups
10. Review audit logs regularly

### Example Production Command
```bash
gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app('production')"
```

---

## 📝 Environment Variables

See `.env.example` for all configuration options:
- `SECRET_KEY` — **Required:** Long random string
- `DATABASE_URL` — Database connection string
- `MAIL_*` — SMTP configuration
- `UPLOAD_FOLDER` — File upload directory
- `MAX_CONTENT_LENGTH` — Max upload size

---

## 🛠️ Development Commands

```bash
# Create migration
flask db migrate -m "Description"

# Apply migrations
flask db upgrade

# Rollback migration
flask db downgrade

# Python shell with app context
flask shell

# Run development server
flask run --debug
```

---

## 📖 API Documentation

### Authentication Endpoints
- `GET /auth/login` — Login page
- `POST /auth/login` — Authenticate user
- `POST /auth/logout` — End session
- `GET /auth/forgot-password` — Password reset request
- `POST /auth/forgot-password` — Send reset email
- `GET /auth/reset-password/<token>` — Reset password page
- `POST /auth/reset-password/<token>` — Update password
- `GET /auth/change-password` — Change password (authenticated)
- `POST /auth/change-password` — Update password

### Protected Routes
- `GET /` — Redirect to dashboard or login
- `GET /dashboard` — Role-specific dashboard
- `GET /admin/` — Admin panel (requires `admin.view`)

---

## 🤝 Contributing

1. Follow PEP 8 style guide
2. Write tests for new features
3. Update documentation
4. Use meaningful commit messages
5. Test on Python 3.12+

---

## 📜 License

Proprietary — Educational institution management system.

---

## 🎓 Technical Stack

- **Backend:** Python 3.12+, Flask 3.1+
- **Database:** SQLAlchemy, SQLite/PostgreSQL
- **Frontend:** Bootstrap 5, Vanilla JS, Chart.js
- **Auth:** Flask-Login, bcrypt
- **Forms:** Flask-WTF, WTForms
- **Email:** Flask-Mail
- **Testing:** pytest, factory-boy
- **Migrations:** Flask-Migrate, Alembic

---

## 📞 Support

For issues or questions:
1. Check logs in `instance/` directory
2. Review audit logs in database
3. Verify environment configuration
4. Check database migrations status

---

**Status:** Stage 6 Complete — Complaints, Sports & Attendance Ready ✅
**Next:** Stage 7 — Analytics & Reports (Final Stage)
