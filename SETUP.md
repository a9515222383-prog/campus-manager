# HostelOS — Setup Guide

## Quick Start (Windows)

### 1. Install Python Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Create Environment File
```powershell
Copy-Item .env.example .env
```

Edit `.env` and set:
```
SECRET_KEY=your-long-random-secret-key-here-min-32-chars
```

### 3. Initialize Database
```powershell
# Create database and tables
python -c "from app import create_app; from app.extensions import db; app = create_app('development'); app.app_context().push(); db.create_all()"
```

### 4. Seed Demo Data
```powershell
python scripts/seed.py
```

This creates:
- **Super Admin:** `admin@hostelos.local` / `ChangeMe123!`
- All system roles and permissions
- Demo institution

### 5. Run Development Server
```powershell
python app.py
```

Visit: http://127.0.0.1:5000

---

## Login Credentials

**Default Admin:**
- Email: `admin@hostelos.local`
- Password: `ChangeMe123!`

**⚠️ IMPORTANT:** Change this password immediately after first login!

---

## Testing

### Run All Tests
```powershell
python -m pytest tests/ -v
```

### Run Specific Test File
```powershell
python -m pytest tests/test_auth.py -v
```

### With Coverage
```powershell
python -m pytest --cov=app --cov-report=html
```

---

## Common Issues

### Issue: `ModuleNotFoundError`
**Solution:** Install dependencies
```powershell
pip install -r requirements.txt
```

### Issue: `sqlite3.OperationalError: unable to open database`
**Solution:** Create instance directory
```powershell
New-Item -ItemType Directory -Path instance -Force
```

### Issue: Email validation errors in tests
**Solution:** Tests use `@example.com` domains (RFC 2606 compliant)

### Issue: `SECRET_KEY` not set
**Solution:** Copy `.env.example` to `.env` and set `SECRET_KEY`

---

## Development Workflow

### 1. Create New Feature Branch
```bash
git checkout -b feature/your-feature
```

### 2. Make Changes
Edit files in `app/` directory

### 3. Run Tests
```powershell
python -m pytest
```

### 4. Test Manually
```powershell
python app.py
```

### 5. Commit Changes
```bash
git add .
git commit -m "feat: your feature description"
```

---

## Database Migrations (Future)

When models change:

### Create Migration
```powershell
flask db migrate -m "Description of changes"
```

### Apply Migration
```powershell
flask db upgrade
```

### Rollback
```powershell
flask db downgrade
```

---

## Production Deployment

### 1. Set Production Environment
```bash
export FLASK_ENV=production
export SECRET_KEY=<strong-secret-here>
export DATABASE_URL=postgresql://user:pass@host:5432/hostelos
```

### 2. Use PostgreSQL
Update `DATABASE_URL` in environment to PostgreSQL connection string

### 3. Run with Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app('production')"
```

### 4. Set Up Reverse Proxy (nginx)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 5. Enable HTTPS
Use Let's Encrypt or your SSL certificate

---

## File Structure Quick Reference

```
app/
├── auth/routes.py        — Login, logout, password reset
├── admin/routes.py       — Admin panel endpoints
├── main/routes.py        — Dashboard, home page
├── models/user.py        — User, Role, Permission models
├── models/hostel.py      — Hostel structure models
├── models/audit.py       — Audit logging
├── templates/            — HTML templates
│   ├── base.html         — Base layout with navbar/sidebar
│   ├── auth/             — Login, password reset pages
│   ├── dashboard/        — Dashboard pages
│   └── partials/         — Reusable components
└── static/
    ├── css/main.css      — Custom styles
    └── js/main.js        — Client-side JS (theme, etc.)
```

---

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | Yes | - | Flask secret key (min 32 chars) |
| `FLASK_ENV` | No | development | Environment (development/testing/production) |
| `DATABASE_URL` | No | SQLite | Database connection string |
| `MAIL_SERVER` | No | localhost | SMTP server |
| `MAIL_PORT` | No | 587 | SMTP port |
| `MAIL_USE_TLS` | No | True | Use TLS for email |
| `MAIL_USERNAME` | No | - | SMTP username |
| `MAIL_PASSWORD` | No | - | SMTP password |
| `UPLOAD_FOLDER` | No | instance/uploads | File upload directory |
| `MAX_CONTENT_LENGTH` | No | 10485760 | Max upload size (10MB) |

---

## Troubleshooting

### Can't log in after seeding
- Check email: `admin@hostelos.local`
- Check password: `ChangeMe123!`
- Verify user is active in database

### Tests failing
- Check `tests/conftest.py` has correct fixture setup
- Verify all dependencies installed
- Clear pytest cache: `rm -rf .pytest_cache`

### Port already in use
Change port in `app.py` or:
```powershell
python -c "from app import create_app; app = create_app(); app.run(port=5001)"
```

---

## Next Steps

After completing setup:

1. ✅ Change default admin password
2. ✅ Verify login works
3. ✅ Explore dashboard
4. ✅ Review user roles and permissions
5. 🔄 Proceed to Stage 2 (User Management UI)

---

## Support Checklist

Before asking for help:
- [ ] Installed all dependencies from `requirements.txt`
- [ ] Created `.env` file with `SECRET_KEY`
- [ ] Ran seed script successfully
- [ ] Can access http://127.0.0.1:5000
- [ ] Tried logging in with default credentials

---

**Status:** Ready for Development ✅
