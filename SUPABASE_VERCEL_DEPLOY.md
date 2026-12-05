# Deploy Flask App with Supabase + Vercel Serverless

## ⚠️ IMPORTANT LIMITATIONS

While we CAN connect to Supabase, **Vercel still cannot run your Flask app** because:
- Vercel = Frontend hosting + Serverless functions (10 second timeout)
- Your app = Full Flask backend (needs persistent process)

## Better Options:

### ✅ Option 1: Supabase Database + PythonAnywhere App (RECOMMENDED)
- Supabase: Free PostgreSQL database (500MB)
- PythonAnywhere: Free Flask hosting
- **This will work perfectly!**

### ✅ Option 2: Supabase Database + Railway App
- Supabase: Database
- Railway: Flask hosting ($5 free credit)

### ❌ Option 3: Supabase + Vercel (WON'T WORK)
- Would require complete rewrite to Next.js
- All your Flask code would be lost

---

# RECOMMENDED: Supabase + PythonAnywhere Deployment

## Part 1: Setup Supabase Database (5 minutes)

### Step 1: Create Supabase Account

1. Go to: https://supabase.com/
2. Sign up (free, no credit card)
3. Click **"New Project"**

### Step 2: Create Project

1. **Organization**: Create new or select existing
2. **Project Name**: `campus-manager`
3. **Database Password**: Create strong password (SAVE IT!)
4. **Region**: Choose closest to India (e.g., Singapore)
5. Click **"Create new project"**
6. Wait 2-3 minutes for setup

### Step 3: Get Database Connection String

1. Go to **Project Settings** (gear icon)
2. Click **Database** in sidebar
3. Scroll to **Connection string**
4. Copy **URI** (not Session pooler)

It looks like:
```
postgresql://postgres:[YOUR-PASSWORD]@db.xxxxx.supabase.co:5432/postgres
```

Replace `[YOUR-PASSWORD]` with your actual password!

### Step 4: Configure Database

1. Go to **SQL Editor**
2. Run this to enable extensions:

```sql
-- Enable UUID extension (if not already enabled)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable pgcrypto for password hashing support
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
```

## Part 2: Deploy to PythonAnywhere (10 minutes)

### Step 1: Sign Up for PythonAnywhere

1. Go to: https://www.pythonanywhere.com/registration/register/beginner/
2. Create FREE account
3. Choose username (becomes your URL)

### Step 2: Clone Your Code

Open **Bash console**:

```bash
cd ~
git clone https://github.com/a9515222383-prog/campus-manager.git
cd campus-manager
```

### Step 3: Create Virtual Environment

```bash
mkvirtualenv --python=/usr/bin/python3.10 campus-env
pip install -r requirements.txt
```

### Step 4: Set Environment Variables

In Bash console:

```bash
export DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@db.xxxxx.supabase.co:5432/postgres"
export FLASK_ENV="production"
export SECRET_KEY="your-random-secret-key-here"
```

Replace with your actual Supabase connection string!

### Step 5: Initialize Database

```bash
cd ~/campus-manager
workon campus-env
python fix_database.py
```

Should show:
```
✅ Database connection successful!
✅ Tables created successfully!
✅ Created 6 roles
✅ Created 5 default users
```

### Step 6: Configure Web App

1. Go to **Web** tab
2. Click **"Add a new web app"**
3. Choose **"Manual configuration"**
4. Choose **Python 3.10**

**Configure WSGI file:**

Click on WSGI configuration file and replace content with:

```python
import sys
import os

# Add project to path
project_home = '/home/YOUR_USERNAME/campus-manager'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Environment variables
os.environ['FLASK_ENV'] = 'production'
os.environ['SECRET_KEY'] = 'your-secret-key-change-this'
os.environ['DATABASE_URL'] = 'postgresql://postgres:YOUR_PASSWORD@db.xxxxx.supabase.co:5432/postgres'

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

**Replace:**
- `YOUR_USERNAME` with your PythonAnywhere username
- `YOUR_PASSWORD` with your Supabase password
- `db.xxxxx.supabase.co` with your actual Supabase host
- `your-secret-key-change-this` with a random string

**Set Virtual Environment:**

In Web tab, **Virtualenv** section:
```
/home/YOUR_USERNAME/.virtualenvs/campus-env
```

**Set Static Files:**

URL: `/static/`
Directory: `/home/YOUR_USERNAME/campus-manager/app/static`

**Click Reload** (green button at top)

### Step 7: Test Your App

Go to: `https://YOUR_USERNAME.pythonanywhere.com/auth/login`

Login: `admin@hostelos.com` / `admin123`

## ✅ Benefits of This Setup

**Supabase (Database):**
- ✅ Free 500MB PostgreSQL
- ✅ Automatic backups
- ✅ Dashboard for data management
- ✅ Real-time features (if needed later)
- ✅ Row-level security
- ✅ RESTful API (bonus)

**PythonAnywhere (App Hosting):**
- ✅ Free Flask hosting
- ✅ No timeout issues
- ✅ Always-on
- ✅ Easy to manage

## 🔧 Supabase Dashboard Features

Access at: https://app.supabase.com

**Table Editor:**
- View all your data
- Add/edit/delete records
- SQL queries

**Database:**
- Connection pooling
- Database settings
- Backups

**SQL Editor:**
- Run custom queries
- Create functions
- Manage tables

**API:**
- Auto-generated REST API
- Auto-generated GraphQL API
- Real-time subscriptions

## 📊 Monitoring

**PythonAnywhere:**
- Error logs (shows Python errors)
- Access logs (shows requests)
- Server logs

**Supabase:**
- Database usage
- API requests
- Connection count
- Storage used

## 🔄 Updating Your App

```bash
cd ~/campus-manager
git pull origin main
workon campus-env
pip install -r requirements.txt  # if requirements changed
# Reload web app from Web tab
```

## 💰 Cost Comparison

### Free Tier

**Supabase Free:**
- 500MB database
- 1GB file storage
- 2GB bandwidth/month
- Unlimited API requests
- Perfect for 100-1000 users

**PythonAnywhere Free:**
- 1 web app
- 512MB storage
- CPU seconds limit (enough for testing)
- MySQL OR external PostgreSQL

**Total: FREE** ✅

### For 10,000 Students

**Supabase Pro ($25/month):**
- 8GB database
- 100GB file storage
- 50GB bandwidth
- No pausing

**PythonAnywhere Web Dev ($5/month):**
- More CPU time
- Custom domain
- Always-on

**Total: $30/month** (vs other platforms $50+)

## 🆘 Troubleshooting

### Cannot connect to Supabase

Check:
1. DATABASE_URL is correct
2. Password is correct (no special chars causing issues)
3. Supabase project is active
4. IP not blocked (Supabase allows all IPs by default)

Test connection:
```bash
workon campus-env
python -c "import psycopg2; conn=psycopg2.connect('YOUR_DATABASE_URL'); print('Connected!')"
```

### Tables not created

```bash
cd ~/campus-manager
workon campus-env
python
>>> from app import create_app, db
>>> app = create_app('production')
>>> with app.app_context():
...     db.create_all()
>>> exit()
```

### App not loading

1. Check error log in Web tab
2. Verify WSGI file configuration
3. Test imports in Bash:
```bash
workon campus-env
python -c "from app import create_app; print('OK')"
```

## 🎯 Default Login Credentials

After `python fix_database.py`:
- **Admin**: admin@hostelos.com / admin123
- **Warden**: warden@hostelos.com / warden123
- **Gate Security**: security@hostelos.com / security123
- **Mess Manager**: mess@hostelos.com / mess123
- **Sports Incharge**: sports@hostelos.com / sports123

## 🔐 Security Best Practices

1. **Change default passwords** after first login
2. **Use strong SECRET_KEY** (32+ random characters)
3. **Keep database password secure**
4. **Enable Row Level Security** in Supabase (optional)
5. **Use environment variables** (never commit passwords)

## 📈 Scaling Up

When you outgrow free tier:

**Supabase Pro ($25/mo):**
- More storage
- More bandwidth
- Point-in-time recovery
- Database backups

**PythonAnywhere ($5-$12/mo):**
- More CPU time
- Custom domain
- HTTPS with your domain
- More storage

## ✅ Post-Deployment Checklist

- [ ] Supabase project created
- [ ] Database connection string copied
- [ ] Tables created successfully
- [ ] PythonAnywhere account created
- [ ] Code cloned from GitHub
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] WSGI file configured
- [ ] Web app reload successful
- [ ] App loads at your URL
- [ ] Can login as admin
- [ ] All modules work (Gate Pass, Sports, Mess, Complaints)

## 🎉 You're Done!

Your app is now running on:
- **Frontend/Backend**: `https://YOUR_USERNAME.pythonanywhere.com`
- **Database**: Supabase PostgreSQL (managed)

This is a **production-ready setup** that scales well!

---

## Alternative: Supabase + Railway

If you prefer Railway over PythonAnywhere:

1. Create Supabase database (same as above)
2. Use Railway for hosting
3. Set DATABASE_URL environment variable in Railway
4. Deploy

Railway config already exists in your project!

---

**Need help?**
- Supabase Docs: https://supabase.com/docs
- PythonAnywhere Help: https://help.pythonanywhere.com/
