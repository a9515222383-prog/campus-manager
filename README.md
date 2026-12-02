# 🏠 Hostel Management System (HostelOS)

**Copyright © 2024 Chowdary. All Rights Reserved.**  
**Proprietary and Confidential Software**

> ⚠️ **NOTICE:** This software is protected by copyright law. Unauthorized copying, modification, distribution, or use is strictly prohibited without explicit written permission from the copyright owner. See [LICENSE](LICENSE) and [COPYRIGHT_NOTICE.md](COPYRIGHT_NOTICE.md) for details.

---

A comprehensive web-based hostel management system built with Flask, designed to streamline hostel operations including gate pass management, sports facility booking, mess management, and complaint tracking.

## ✨ Features

### 🎫 Gate Pass Management
- Students can request gate passes online
- Warden approval workflow
- QR code and 6-digit OTP generation
- Exit/Entry scanning by security
- Automatic time tracking
- SMS notifications to parents
- Overdue detection and alerts

### 🏀 Sports Facility Booking
- 8 sports facilities (Basketball, Football, Badminton, Cricket, etc.)
- Online booking system with time slots
- Sports Incharge approval workflow
- Booking history and tracking
- Facility availability management

### 🍽️ Mess Management
- 131+ inventory items tracking
- Daily usage recording
- Student attendance marking
- Bill generation
- Menu management

### 📢 Complaint Management
- Online complaint submission
- Category-based organization
- Status tracking (Open, In Progress, Resolved)
- Comment/update system
- Priority management

### 👥 User Management
- Role-based access control (8 roles)
- Super Admin, Warden, Security, Mess Manager, etc.
- Student profiles with room allocation
- Secure authentication

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- SQLite (for development) or PostgreSQL (for production)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "B-Tech Projects\Chowdary 3"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy example environment file
   cp .env.example .env
   
   # Edit .env with your configuration
   # Set SECRET_KEY, database URL, etc.
   ```

5. **Initialize database**
   ```bash
   # Run migrations
   flask db upgrade
   
   # Create initial data (roles, permissions, sample users)
   python create_initial_data.py
   ```

6. **Run the application**
   ```bash
   # Development
   python run.py
   
   # Production (Windows)
   start_production.bat
   
   # Production (Linux/Mac)
   ./start_production.sh
   ```

7. **Access the application**
   - Open browser: http://localhost:5000 (dev) or http://localhost:8000 (prod)
   - Login with default credentials (see below)

## 👤 Default User Accounts

| Role | Username | Password | Purpose |
|------|----------|----------|---------|
| Super Admin | superadmin | password | Full system access |
| Security | security1 | password | Gate scanning |
| Sports Incharge | sports_incharge | sports123 | Sports approvals |
| Mess Manager | messmgr1 | password | Mess operations |
| Warden | warden1 | password | Student management |

**⚠️ IMPORTANT**: Change all passwords after first login!

## 📁 Project Structure

```
hostel-management-system/
├── app/
│   ├── __init__.py              # App factory
│   ├── models/                  # Database models
│   │   ├── user.py
│   │   ├── gate_pass.py
│   │   ├── sports.py
│   │   ├── mess.py
│   │   └── complaint.py
│   ├── auth/                    # Authentication routes
│   ├── gate_pass/               # Gate pass module
│   ├── sports/                  # Sports booking module
│   ├── mess/                    # Mess management module
│   ├── complaints/              # Complaints module
│   ├── students/                # Student management
│   ├── admin/                   # Admin panel
│   ├── main/                    # Main/dashboard routes
│   ├── templates/               # HTML templates
│   ├── static/                  # CSS, JS, images
│   ├── extensions.py            # Flask extensions
│   └── services/                # Business logic
├── migrations/                  # Database migrations
├── instance/                    # Instance-specific files
│   ├── hostelOS.db             # SQLite database
│   ├── uploads/                # Uploaded files
│   └── backups/                # Database backups
├── tests/                       # Test files
├── config.py                    # Configuration
├── run.py                       # Development server
├── pre_deployment_check.py      # System verification
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Flask
SECRET_KEY=your-secret-key-here
FLASK_ENV=production

# Database
DATABASE_URL=sqlite:///instance/hostelOS.db

# Mail (Optional)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# SMS (Optional)
SMS_ENABLED=false
TWILIO_ACCOUNT_SID=your-sid
TWILIO_AUTH_TOKEN=your-token
TWILIO_PHONE_NUMBER=+1234567890
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run pre-deployment checks
python pre_deployment_check.py
```

## 🚀 Deployment

### Pre-Deployment Checklist

1. Run pre-deployment check:
   ```bash
   python pre_deployment_check.py
   ```

2. Update configuration:
   - Change SECRET_KEY
   - Set production database URL
   - Enable HTTPS settings
   - Configure mail/SMS services

3. Database migration:
   ```bash
   flask db upgrade
   ```

4. Collect static files and set permissions

5. Start production server:
   ```bash
   # Using Gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app('production')"
   ```

### Detailed Deployment Guide
See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for complete production deployment instructions.

## 📊 Database Schema

The system uses SQLAlchemy ORM with the following main tables:
- **users** - User accounts and authentication
- **roles** - Role definitions
- **permissions** - Permission system
- **gate_passes** - Gate pass requests and tracking
- **sports_facilities** - Sports facility definitions
- **sports_bookings** - Sports facility bookings
- **mess_inventory** - Mess inventory items
- **complaints** - Student complaints
- **student_profiles** - Student information
- **room_allocations** - Room assignments

## 🔐 Security Features

- ✅ CSRF protection enabled
- ✅ Session security (HTTP-only cookies)
- ✅ Password hashing (bcrypt)
- ✅ Role-based access control
- ✅ SQL injection prevention (ORM)
- ✅ XSS protection
- ✅ Rate limiting
- ✅ Secure session management

## 🐛 Troubleshooting

### Common Issues

**Gate Scanner Error: "Unexpected token '<'"**
- ✅ Fixed in latest version
- API endpoints now return JSON properly

**Sports Facilities Not Showing**
- Run: `python create_sports_facilities.py`

**Login Issues**
- Check username/password
- Verify user has correct role
- Check database connection

**Database Errors**
- Run: `flask db upgrade`
- Check DATABASE_URL in .env

## 📝 Recent Updates

### Version 1.0.0 (December 2024)
- ✅ Fixed Gate Scanner JSON error
- ✅ Implemented Sports Incharge approval workflow
- ✅ Added 8 sports facilities
- ✅ Fixed time display (now uses local time)
- ✅ Enhanced security configuration
- ✅ Added comprehensive testing
- ✅ Created deployment guide

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `pytest`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 👨‍💻 Support

For issues and questions:
- Run pre-deployment check: `python pre_deployment_check.py`
- Check logs: `logs/app.log`, `logs/error.log`
- Review [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

## 🎯 Roadmap

- [ ] Mobile app integration
- [ ] Advanced analytics dashboard
- [ ] Automated report generation
- [ ] Parent portal
- [ ] Hostel fee online payment
- [ ] Visitor management system
- [ ] Laundry management
- [ ] Study room booking

---

**Built with ❤️ using Flask**

*Last Updated: December 2024*
