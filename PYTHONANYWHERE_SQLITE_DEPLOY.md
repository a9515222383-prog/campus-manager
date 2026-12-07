# PythonAnywhere Deployment with SQLite (No External Database!)

## ✅ Perfect Solution: SQLite Only

**No Supabase, No MySQL, No External Services!**

Your app will use a **local SQLite database file** - simple, fast, and completely self-contained.

### ✅ Why SQLite Works:
- Built-in with Python (no installation)
- Single file database
- Perfect for 500-2000 students
- No external dependencies
- Zero configuration
- Works immediately!

---

## 🚀 Deployment Steps (10 Minutes)

### STEP 1: Sign Up for PythonAnywhere (2 min)

1. Go to: https://www.pythonanywhere.com/registration/register/beginner/
2. Create **FREE** account
3. Choose username (becomes your URL: `username.pythonanywhere.com`)
4. No credit card needed!

### STEP 2: Clone Your Code (1 min)

After signup, open **Bash console** and run:

```bash
cd ~
git clone https://github.com/a9515222383-prog/campus-manager.git
cd campus-manager
```

### STEP 3: Create Virtual Environment (2 min)

```bash
mkvirtualenv --python=/usr/bin/python3.10 campus-env
pip install -r requirements.txt
```

Wait 2-3 minutes for installation.

### STEP 4: Initialize SQLite Database (1 min)

```bash
cd ~/campus-manager

# Create instance directory
mkdir -p instance

# Set environment variables
export FLASK_ENV="production"
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"

# Use SQLite database (no external database needed!)
export DATABASE_URL="sqlite:////home/$USER/campus-manager/instance/hostelOS.db"

# Initialize database
python fix_database.py
```

You should see:
```
✅ Database connection successful!
✅ Tables created successfully!
✅ Created 6 roles
✅ Created 5 default users
✅ DATABASE INITIALIZED SUCCESSFULLY!
```

### STEP 5: Create Web App (1 min)

1. Go to **"Web"** tab
2. Click **"Add a new web app"**
3. Choose **"Manual configuration"**
4. Select **"Python 3.10"**
5. Click through to finish

### STEP 6: Configure WSGI File (2 min)

1. On Web tab, find **"Code"** section
2. Click **WSGI configuration file** link
3. **Delete all content**
4. Paste this (replace `YOUR_USERNAME`):

```python
import sys
import os

# Add project to path
project_home = '/home/YOUR_USERNAME/campus-manager'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Environment variables
os.environ['FLASK_ENV'] = 'production'
os.environ['SECRET_KEY'] = 'campus-manager-secret-key-change-this-in-production'

# SQLite database (local file - no external database!)
os.environ['DATABASE_URL'] = 'sqlite:////home/YOUR_USERNAME/campus-manager/instance/hostelOS.db'

# Email config (optional)
os.environ['MAIL_SERVER'] = 'smtp-relay.brevo.com'
os.environ['MAIL_PORT'] = '587'
os.environ['MAIL_USE_TLS'] = 'True'
os.environ['MAIL_USERNAME'] = 'avinash1223ra@gmail.com'
os.environ['MAIL_PASSWORD'] = 'bskWqvs83Dz34hj'
os.environ['MAIL_DEFAULT_SENDER'] = 'avinash1223ra@gmail.com'
os.environ['MAIL_SUPPRESS_SEND'] = 'True'

# Import Flask app
from wsgi import app as application
```

**Replace `YOUR_USERNAME` with your PythonAnywhere username!**

5. Click **Save** (Ctrl+S)

### STEP 7: Set Virtual Environment (1 min)

1. On Web tab, find **"Virtualenv"** section
2. Enter: `/home/YOUR_USERNAME/.virtualenvs/campus-env`
3. Replace `YOUR_USERNAME` with your username

### STEP 8: Configure Static Files (1 min)

In **"Static files"** section:

**URL**: `/static/`  
**Directory**: `/home/YOUR_USERNAME/campus-manager/app/static`

Replace `YOUR_USERNAME` with your username.

### STEP 9: Reload Web App

Click the big green **"Reload"** button at top.

### STEP 10: Test Your App! 🎉

Go to: `https://YOUR_USERNAME.pythonanywhere.com/auth/login`

Login:
- **Email**: admin@hostelos.com
- **Password**: admin123

---

## ✅ Benefits of SQLite Setup

**No External Dependencies:**
- ✅ No Supabase needed
- ✅ No MySQL needed
- ✅ No PostgreSQL needed
- ✅ No external services
- ✅ Database file is WITH your app

**Simple & Fast:**
- ✅ One file database (`instance/hostelOS.db`)
- ✅ Automatic backups (backup the file)
- ✅ Easy to manage
- ✅ Fast for small-medium apps
- ✅ Zero configuration

**Perfect For:**
- 100-2000 concurrent students
- Testing and development
- Small to medium deployments
- When you don't want external dependencies

---

## 📊 Database File Location

Your SQLite database is at:
```
/home/YOUR_USERNAME/campus-manager/instance/hostelOS.db
```

**To backup:**
```bash
cd ~/campus-manager/instance
cp hostelOS.db hostelOS_backup_$(date +%Y%m%d).db
```

**To view/edit data:**
```bash
cd ~/campus-manager/instance
sqlite3 hostelOS.db
# SQL commands:
# .tables          - List all tables
# SELECT * FROM users LIMIT 10;  - View users
# .exit           - Exit
```

---

## 🔄 Updating Your App

After making code changes:

```bash
cd ~/campus-manager
git pull origin main
workon campus-env

# If requirements changed:
pip install -r requirements.txt

# Reload from Web tab
```

---

## 📈 When to Upgrade from SQLite

SQLite is perfect for most cases, but consider PostgreSQL/MySQL when:

- More than 2000 concurrent users
- Heavy write operations (100+ writes/second)
- Need advanced features (full-text search, JSON queries)
- Need horizontal scaling

For your hostel management with 1500-10000 students:
- **SQLite**: Perfect! ✅ (not all students access simultaneously)
- Real concurrent users: ~100-500
- SQLite handles this easily

---

## 🛠️ Troubleshooting

### "No such table" error

```bash
cd ~/campus-manager
workon campus-env
export DATABASE_URL="sqlite:////home/$USER/campus-manager/instance/hostelOS.db"
python fix_database.py
```

### Database locked error

This happens with heavy concurrent writes. Solutions:
1. Wait a few seconds and retry
2. Increase SQLite timeout in config.py:
```python
SQLALCHEMY_ENGINE_OPTIONS = {
    "connect_args": {"timeout": 30}
}
```

### Cannot write to database

Check permissions:
```bash
chmod 755 ~/campus-manager/instance
chmod 644 ~/campus-manager/instance/hostelOS.db
```

---

## 💰 Cost

**PythonAnywhere Free + SQLite:**
- Web hosting: FREE
- Database: FREE (included)
- Storage: 512MB (plenty for database)
- CPU: Limited daily quota

**Total: $0** ✅

**For 10,000 students upgrade to:**
- PythonAnywhere Web Dev: $5/month
- More CPU time
- Custom domain
- Still using SQLite (no extra cost!)

**Total: $5/month** (cheapest possible!)

---

## ✅ Post-Deployment Checklist

- [ ] PythonAnywhere account created
- [ ] Code cloned from GitHub
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] SQLite database initialized (`fix_database.py` ran successfully)
- [ ] WSGI file configured with correct username
- [ ] Virtual environment path set
- [ ] Static files configured
- [ ] Web app reloaded
- [ ] App loads at your URL
- [ ] Can login as admin
- [ ] All modules work (Gate Pass, Sports, Mess, Complaints)

---

## 🎯 Summary

**What You Have:**
- Flask App: PythonAnywhere (free)
- Database: SQLite (built-in, no external service)
- Storage: Local file with your app

**What You DON'T Need:**
- ❌ Supabase
- ❌ MySQL
- ❌ PostgreSQL
- ❌ Firebird
- ❌ Any external database service

**Result:**
✅ Completely self-contained
✅ Zero external dependencies
✅ Works perfectly for your needs
✅ 100% FREE

---

## 🚀 Ready to Deploy?

1. Create PythonAnywhere account
2. Run the commands above
3. Your app will be live in 10 minutes!

No external databases needed! 🎉
