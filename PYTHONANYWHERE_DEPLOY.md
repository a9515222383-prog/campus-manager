# 🐍 Deploy HostelOS to PythonAnywhere - Easiest Method

## Why PythonAnywhere?
- ✅ Specifically designed for Python/Flask
- ✅ Free tier with MySQL included
- ✅ No credit card needed
- ✅ Very beginner-friendly
- ✅ Web-based file editor
- ✅ Always-on (no sleeping)

---

## 📋 Step-by-Step Guide

### Step 1: Sign Up (2 minutes)

1. Go to: **https://www.pythonanywhere.com**
2. Click **"Start running Python online in less than a minute"**
3. Click **"Create a Beginner account"**
4. Fill in: username, email, password
5. No credit card required!

### Step 2: Clone Your Repository (3 minutes)

1. After login, click **"Consoles"** tab
2. Click **"Bash"** to open a terminal
3. Run these commands:

```bash
# Clone your repository
git clone https://github.com/avi3221ra-max/hostelos.git

# Enter directory
cd hostelos

# Create virtual environment
python3.10 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies (this takes 3-5 minutes)
pip install -r requirements.txt
```

### Step 3: Create MySQL Database (2 minutes)

1. Click **"Databases"** tab
2. Under "Create database", enter: `hosteldb`
3. Click **"Create"**
4. Note your database details:
   - **Host:** `yourusername.mysql.pythonanywhere-services.com`
   - **Database name:** `yourusername$hosteldb`
   - **Username:** Your PythonAnywhere username
   - **Password:** The one you just set

### Step 4: Configure Environment (3 minutes)

Back in the Bash console:

```bash
cd ~/hostelos

# Create .env file
cat > .env << 'EOF'
SECRET_KEY=1df31e1aa408405a87fc0fbcca6adadbb0d0aa9359c56dfb992987da5321925f
FLASK_ENV=production
DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@USERNAME.mysql.pythonanywhere-services.com/USERNAME$hosteldb
EOF

# Edit the file to replace USERNAME and PASSWORD
nano .env
```

Replace:
- `USERNAME` with your PythonAnywhere username (3 places)
- `PASSWORD` with your MySQL password

Press `Ctrl+X`, then `Y`, then `Enter` to save.

### Step 5: Initialize Database (2 minutes)

```bash
# Activate virtual environment
source ~/hostelos/venv/bin/activate

# Initialize database
cd ~/hostelos
python init_db.py

# Seed database
python scripts/seed.py
```

### Step 6: Create Web App (5 minutes)

1. Click **"Web"** tab
2. Click **"Add a new web app"**
3. Click **"Next"**
4. Select **"Manual configuration"**
5. Select **"Python 3.10"**
6. Click **"Next"**

### Step 7: Configure Web App

On the Web tab, scroll down and configure:

#### A. Virtualenv
```
/home/YOURUSERNAME/hostelos/venv
```
(Replace YOURUSERNAME with your actual username)

#### B. WSGI Configuration File

Click the WSGI file link (looks like: `/var/www/yourusername_pythonanywhere_com_wsgi.py`)

**Delete everything** and replace with:

```python
import sys
import os
from dotenv import load_dotenv

# Add your project directory to the sys.path
project_home = '/home/YOURUSERNAME/hostelos'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Load environment variables
load_dotenv(os.path.join(project_home, '.env'))

# Import Flask app
from app import create_app
application = create_app('production')
```

Replace `YOURUSERNAME` with your actual username.

Click **"Save"**

#### C. Static Files (Optional but recommended)

Add these mappings:
- URL: `/static/`
- Directory: `/home/YOURUSERNAME/hostelos/app/static`

### Step 8: Start Your App!

1. Scroll to the top
2. Click the big green **"Reload"** button
3. Click the link: `yourusername.pythonanywhere.com`
4. Your app should be live! 🎉

---

## 🔐 Login Credentials

Once deployed, login with:
- **Email:** `admin@hostelos.local`
- **Password:** `ChangeMe123!`

---

## 🐛 Troubleshooting

### Error: "Something went wrong"

Check the error log:
1. Web tab → scroll to "Log files"
2. Click the **error.log** link
3. Look for the actual error message

Common issues:

**ModuleNotFoundError:**
```bash
cd ~/hostelos
source venv/bin/activate
pip install -r requirements.txt
```

**Database connection error:**
- Check DATABASE_URL in .env file
- Verify MySQL username and password
- Make sure database name has your username prefix

**ImportError:**
```bash
cd ~/hostelos
source venv/bin/activate
pip install python-dotenv
```

### App won't start

1. Check WSGI configuration file
2. Make sure paths use YOUR username
3. Check error.log for details
4. Try reloading: Web tab → Reload button

### Database is empty

```bash
cd ~/hostelos
source venv/bin/activate
python init_db.py
python scripts/seed.py
```

---

## 💡 Important Notes

### MySQL vs PostgreSQL

PythonAnywhere uses MySQL, but your code works with it! The config automatically detects the database type.

### File Uploads

Free tier has limited storage. If you need more space for uploaded files, consider upgrading or using external storage (AWS S3).

### Custom Domain

Free tier uses: `yourusername.pythonanywhere.com`

For custom domain, upgrade to paid plan ($5/month).

### Always-On

Unlike some free tiers, PythonAnywhere apps don't sleep! Your app is always accessible.

---

## 🔄 Updating Your App

When you push changes to GitHub:

```bash
# SSH into PythonAnywhere console
cd ~/hostelos
git pull origin main

# Reload app
# Go to Web tab → Click "Reload" button
```

---

## 📊 Free Tier Limits

- **Web app:** 1 app always-on
- **Storage:** 512 MB
- **MySQL:** 512 MB database
- **Console:** Available anytime
- **Custom domain:** Not included (paid only)

---

## ✅ Complete Checklist

- [ ] Sign up for PythonAnywhere account
- [ ] Clone repository from GitHub
- [ ] Create virtual environment
- [ ] Install requirements.txt
- [ ] Create MySQL database
- [ ] Create and configure .env file
- [ ] Initialize database (init_db.py)
- [ ] Seed database (seed.py)
- [ ] Create web app (manual config)
- [ ] Set virtualenv path
- [ ] Configure WSGI file
- [ ] Add static files mapping
- [ ] Reload web app
- [ ] Test login with admin credentials
- [ ] Change default passwords

---

## 🎉 Success!

Your app should now be live at:
```
https://yourusername.pythonanywhere.com
```

**Repository:**
```
https://github.com/avi3221ra-max/hostelos
```

---

**Total time:** 15-20 minutes  
**Difficulty:** Easy  
**Cost:** Free forever

Need help? Check the error.log or PythonAnywhere forums!
