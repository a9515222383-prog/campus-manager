# PythonAnywhere Deployment Guide - Campus Manager

## ✅ Why PythonAnywhere?
- ✅ **FREE tier** (no credit card required)
- ✅ **Flask-friendly** (designed for Python web apps)
- ✅ **PostgreSQL included** (or MySQL free)
- ✅ **Simple setup** (no complex configuration)
- ✅ **Fast deployment** (10-15 minutes total)
- ✅ **No timeout issues** (unlike Render)

## 📋 Step-by-Step Deployment (15 minutes)

### STEP 1: Sign Up (2 minutes)

1. Go to: https://www.pythonanywhere.com/registration/register/beginner/
2. Create free account (Beginner plan)
3. Username will be your subdomain: `yourusername.pythonanywhere.com`
4. Verify email

### STEP 2: Upload Your Code (3 minutes)

**Option A: Using Git (Recommended)**

1. Open **Bash console** from PythonAnywhere dashboard
2. Run these commands:

```bash
cd ~
git clone https://github.com/a9515222383-prog/campus-manager.git
cd campus-manager
```

**Option B: Upload ZIP**

1. Download your project as ZIP from GitHub
2. Go to **Files** tab in PythonAnywhere
3. Upload ZIP
4. Unzip in Bash console:
```bash
cd ~
unzip campus-manager.zip
cd campus-manager
```

### STEP 3: Create Virtual Environment (2 minutes)

In the Bash console:

```bash
cd ~/campus-manager
mkvirtualenv --python=/usr/bin/python3.10 campus-env
pip install -r requirements.txt
```

### STEP 4: Setup Database (3 minutes)

**Using MySQL (Free on PythonAnywhere):**

1. Go to **Databases** tab
2. Click "Initialize MySQL"
3. Set a password (save it!)
4. Create database: `campusmanager`

In Bash console:

```bash
# Update DATABASE_URL in .env or directly in config
export DATABASE_URL="mysql://yourusername:yourpassword@yourusername.mysql.pythonanywhere-services.com/campusmanager"
```

**Initialize the database:**

```bash
cd ~/campus-manager
workon campus-env
python fix_database.py
```

### STEP 5: Configure Web App (5 minutes)

1. Go to **Web** tab
2. Click **"Add a new web app"**
3. Choose **"Manual configuration"** (NOT Flask wizard)
4. Choose **Python 3.10**

**Configure WSGI file:**

1. Click on WSGI configuration file link
2. Delete all content
3. Paste this:

```python
import sys
import os

# Add your project directory to the sys.path
project_home = '/home/yourusername/campus-manager'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Set environment variables
os.environ['FLASK_ENV'] = 'production'
os.environ['SECRET_KEY'] = 'your-secret-key-here-change-this'
os.environ['DATABASE_URL'] = 'mysql://yourusername:yourpassword@yourusername.mysql.pythonanywhere-services.com/campusmanager'

# Import the Flask app
from wsgi import app as application
```

**Replace:**
- `yourusername` with your actual PythonAnywhere username
- `yourpassword` with your MySQL password
- `your-secret-key-here-change-this` with a random string

4. Save the file (Ctrl+S)

**Set Virtual Environment:**

1. Go back to **Web** tab
2. Find **"Virtualenv"** section
3. Enter: `/home/yourusername/.virtualenvs/campus-env`

**Set Static Files:**

1. In **Static files** section, add:
   - URL: `/static/`
   - Directory: `/home/yourusername/campus-manager/app/static`

2. Click **Reload** button (green button at top)

### STEP 6: Test Your App (1 minute)

1. Click the link at top: `https://yourusername.pythonanywhere.com`
2. Should redirect to `/auth/login`
3. Login: `admin@hostelos.com` / `admin123`

## 🔧 Troubleshooting

### 500 Internal Server Error

Check error logs:

1. Go to **Web** tab
2. Click **"Error log"** link
3. Look for Python traceback
4. Fix the error shown

Common issues:
- Wrong database URL
- Virtual environment not activated
- Missing dependencies

### Database Connection Error

```bash
# In Bash console
cd ~/campus-manager
workon campus-env
python
>>> from app import create_app, db
>>> app = create_app('production')
>>> with app.app_context():
...     db.create_all()
>>> exit()
```

### Module Not Found Error

```bash
# Reinstall dependencies
workon campus-env
pip install -r requirements.txt
```

### Static Files Not Loading

Check static files configuration:
- URL: `/static/`
- Directory path is correct
- Reload the web app

## 📝 Configuration Summary

**Free Tier Limits:**
- 1 web app
- 512MB storage
- CPU seconds per day (enough for testing)
- MySQL database included

**Your App URLs:**
- Main: `https://yourusername.pythonanywhere.com`
- Login: `https://yourusername.pythonanywhere.com/auth/login`
- Health: `https://yourusername.pythonanywhere.com/health`

## 🔄 Updating Your App

After making code changes:

```bash
cd ~/campus-manager
git pull origin main
workon campus-env
# If requirements changed:
pip install -r requirements.txt
# Reload web app from Web tab
```

## 🎯 Default Login Credentials

After initialization:
- **Admin**: admin@hostelos.com / admin123

## 💡 Tips

1. **Keep Bash console open** while testing
2. **Check error logs** immediately if something fails
3. **Reload web app** after ANY code change
4. **Use error log** - it shows exact Python errors
5. **Test in Bash first** - Run Python commands to verify setup

## 🆘 If Still Having Issues

1. Check error log (most important!)
2. Test imports in Bash:
   ```bash
   workon campus-env
   python -c "from app import create_app; print('OK')"
   ```
3. Test database connection:
   ```bash
   python -c "from app import create_app, db; app=create_app('production'); app.app_context().push(); print(db.engine.url)"
   ```

## 📊 Monitoring

- **Access logs**: Shows all requests
- **Error logs**: Shows Python errors
- **Server logs**: Shows server issues

All available in **Web** tab.

## ✅ Post-Deployment Checklist

- [ ] App loads at yourusername.pythonanywhere.com
- [ ] /health returns {"status": "healthy"}
- [ ] Can login as admin
- [ ] All 4 modules accessible (Gate Pass, Sports, Mess, Complaints)
- [ ] Database persists data between requests

## 🚀 Going Live

Your app is now at: `https://yourusername.pythonanywhere.com`

Share this URL with users!

**Free tier is perfect for:**
- Testing and development
- Small user base (10-50 concurrent)
- Class projects and demos

**Upgrade to paid ($5/month) for:**
- Custom domain
- More CPU time
- More storage
- Higher performance

---

## Need Help?

1. PythonAnywhere Forum: https://www.pythonanywhere.com/forums/
2. Help pages: https://help.pythonanywhere.com/
3. Email support: support@pythonanywhere.com

Good luck! 🎉
