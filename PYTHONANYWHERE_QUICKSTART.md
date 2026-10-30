# 🚀 PythonAnywhere Quick Start (15 minutes)

## Step 1: Sign Up (2 min)
1. Go to: **https://www.pythonanywhere.com**
2. Click **"Start running Python online"**
3. Sign up for **FREE Beginner account**
4. No credit card needed!

---

## Step 2: Get Your Code (3 min)

Open **Bash console** (Consoles tab → Bash):

```bash
git clone https://github.com/avi3221ra-max/hostelos.git
cd hostelos
bash pythonanywhere_setup.sh
```

Wait 3-5 minutes for dependencies to install.

---

## Step 3: Create Database (2 min)

1. Go to **Databases** tab
2. Set MySQL password (if first time)
3. Create database: `hosteldb`
4. Note your connection details

---

## Step 4: Configure Environment (2 min)

In Bash console:

```bash
cd ~/hostelos
nano .env
```

Paste this (replace USERNAME and PASSWORD):

```
SECRET_KEY=1df31e1aa408405a87fc0fbcca6adadbb0d0aa9359c56dfb992987da5321925f
FLASK_ENV=production
DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@USERNAME.mysql.pythonanywhere-services.com/USERNAME$hosteldb
```

Press: `Ctrl+X` → `Y` → `Enter`

---

## Step 5: Initialize Database (1 min)

```bash
source venv/bin/activate
python init_db.py
python scripts/seed.py
```

---

## Step 6: Create Web App (3 min)

1. **Web** tab → **Add a new web app**
2. Click **Next**
3. Select **Manual configuration**
4. Select **Python 3.10**
5. Click **Next**

---

## Step 7: Configure Web App (2 min)

### A. Set Virtualenv:
```
/home/YOURUSERNAME/hostelos/venv
```

### B. Edit WSGI File:

Click WSGI file link, **delete everything**, paste:

```python
import sys
import os
from dotenv import load_dotenv

# CHANGE 'YOURUSERNAME' TO YOUR ACTUAL USERNAME!
project_home = '/home/YOURUSERNAME/hostelos'

if project_home not in sys.path:
    sys.path.insert(0, project_home)

load_dotenv(os.path.join(project_home, '.env'))

from app import create_app
application = create_app('production')
```

**Replace YOURUSERNAME with your actual username (3 places)!**

Click **Save**

### C. Static Files (optional):

Add mapping:
- URL: `/static/`  
- Directory: `/home/YOURUSERNAME/hostelos/app/static`

---

## Step 8: Launch! 🚀

1. Click green **Reload** button
2. Click your URL: `yourusername.pythonanywhere.com`
3. Login: `admin@hostelos.local` / `ChangeMe123!`

**DONE!** 🎉

---

## ⚡ Quick Commands Reference

```bash
# Activate environment
cd ~/hostelos
source venv/bin/activate

# Update code
git pull origin main

# Restart app
# Go to Web tab → Click Reload button

# Check logs
# Web tab → Log files → error.log

# Reinitialize database
python init_db.py
python scripts/seed.py
```

---

## 🐛 Troubleshooting

**Import Error?**
```bash
cd ~/hostelos
source venv/bin/activate
pip install -r requirements.txt
```

**Database Error?**
- Check .env file has correct DATABASE_URL
- Verify MySQL password is correct
- Make sure database name has your username prefix: `username$hosteldb`

**Can't see app?**
- Check WSGI file has YOUR username (not YOURUSERNAME)
- Check error.log in Web tab
- Make sure you clicked Reload button

---

## 📊 What You Get

- **URL:** `yourusername.pythonanywhere.com`
- **Always On:** No sleeping!
- **Free Tier:** 512MB storage, 512MB MySQL
- **8 User Accounts:** Ready to test
- **All Features:** Gate pass, Finance, Mess, etc.

---

## 🎯 Total Time: ~15 minutes

Ready to deploy? Follow these steps and you'll be live in 15 minutes!

For detailed guide, see: `PYTHONANYWHERE_DEPLOY.md`
