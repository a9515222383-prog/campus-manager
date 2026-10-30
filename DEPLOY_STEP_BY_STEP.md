# 🎬 HostelOS Deployment - Click-by-Click Guide

Follow these EXACT steps. Don't skip anything!

---

## ⏱️ Total Time: 15 minutes

---

## 🟢 STEP 1: Create Account (2 minutes)

1. Open browser
2. Go to: `https://www.pythonanywhere.com`
3. Click the blue button: **"Start running Python online in less than a minute"**
4. Click: **"Create a Beginner account"**
5. Fill in:
   - Username: (choose something simple, remember it!)
   - Email: your email
   - Password: (remember this!)
6. Click: **"Register"**
7. Check your email and verify
8. Login with your username and password

✅ **You're in!** You should see the PythonAnywhere dashboard.

---

## 🟢 STEP 2: Open Terminal (1 minute)

1. Look at the top menu
2. Click: **"Consoles"** tab
3. Click the button: **"$ Bash"** (it has a $ symbol)
4. Wait for terminal to open (black screen with text)

✅ **Terminal is ready!** You'll see something like: `username ~ $`

---

## 🟢 STEP 3: Get Your Code (5 minutes)

**Type these commands EXACTLY** (press Enter after each):

```bash
git clone https://github.com/avi3221ra-max/hostelos.git
```
*Wait 10 seconds*

```bash
cd hostelos
```

```bash
python3.10 -m venv venv
```
*Wait 30 seconds*

```bash
source venv/bin/activate
```

```bash
pip install -r requirements.txt
```
*⏰ WAIT 4-5 MINUTES - You'll see lots of text scrolling*

When it stops and shows `username ~ $ ` again:

✅ **Code is installed!**

---

## 🟢 STEP 4: Create Database (2 minutes)

1. At the TOP of the page, click: **"Databases"** tab
2. Look for **"MySQL"** section
3. If you see "Set a password first":
   - Type a password (remember it!)
   - Click: **"Set MySQL password"**
4. Under **"Create database"**:
   - Type: `hosteldb`
   - Click: **"Create"**
5. Scroll down, look for section **"Database details"**
6. You'll see something like:
   ```
   Host: username.mysql.pythonanywhere-services.com
   Database name: username$hosteldb
   ```

✅ **Database created!** Keep this page open, you'll need these details.

---

## 🟢 STEP 5: Configure App (3 minutes)

1. Go back to **"Consoles"** tab
2. Click your Bash console (it should still be open)
3. Type:

```bash
cd ~/hostelos
```

```bash
nano .env
```

4. **TYPE THIS** (replace USERNAME and PASSWORD):

```
SECRET_KEY=1df31e1aa408405a87fc0fbcca6adadbb0d0aa9359c56dfb992987da5321925f
FLASK_ENV=production
DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@USERNAME.mysql.pythonanywhere-services.com/USERNAME$hosteldb
```

**IMPORTANT REPLACEMENTS:**
- Replace `USERNAME` with your PythonAnywhere username (3 places!)
- Replace `PASSWORD` with your MySQL password (1 place!)

5. Press: `Ctrl` + `X`
6. Press: `Y`
7. Press: `Enter`

✅ **Configuration saved!**

---

## 🟢 STEP 6: Setup Database (1 minute)

Type these commands:

```bash
source venv/bin/activate
```

```bash
python init_db.py
```
*You should see: "✓ Database tables created successfully!"*

```bash
python scripts/seed.py
```
*You should see: "✓ Created 8 user accounts"*

✅ **Database ready!**

---

## 🟢 STEP 7: Create Web App (2 minutes)

1. At the TOP, click: **"Web"** tab
2. Click big button: **"Add a new web app"**
3. Your domain shows, click: **"Next"**
4. Select: **"Manual configuration"** (NOT Flask!)
5. Select: **"Python 3.10"**
6. Click: **"Next"**
7. Wait... it creates the app
8. You'll see a page with lots of settings

✅ **Web app created!**

---

## 🟢 STEP 8: Configure Web App - Part A (2 minutes)

**Still on the Web tab**, scroll down to section called **"Virtualenv"**:

1. Look for the input box
2. Type: `/home/YOURUSERNAME/hostelos/venv`
   - **Replace YOURUSERNAME with YOUR actual username!**
3. Click the checkmark ✓ next to the box

✅ **Virtualenv set!**

---

## 🟢 STEP 9: Configure Web App - Part B (3 minutes)

**Still on Web tab**, scroll to **"Code"** section:

1. Look for **"WSGI configuration file:"**
2. Click the blue link (looks like: `/var/www/username_pythonanywhere_com_wsgi.py`)
3. A text editor opens
4. Press `Ctrl` + `A` (select all)
5. Press `Delete` (delete everything)
6. Copy and paste THIS:

```python
import sys
import os
from dotenv import load_dotenv

project_home = '/home/YOURUSERNAME/hostelos'

if project_home not in sys.path:
    sys.path.insert(0, project_home)

load_dotenv(os.path.join(project_home, '.env'))

from app import create_app
application = create_app('production')
```

7. **IMPORTANT:** Replace `YOURUSERNAME` with your actual username (3 places in the code!)
8. Click: **"Save"** button (top right)
9. Close the editor tab

✅ **WSGI configured!**

---

## 🟢 STEP 10: Launch Your App! 🚀

1. Go back to **"Web"** tab
2. Scroll to the TOP
3. Find the big green button: **"Reload yourusername.pythonanywhere.com"**
4. Click it!
5. Wait 10 seconds
6. Click the link: **"yourusername.pythonanywhere.com"**

✅ **YOUR APP IS LIVE!** 🎉

---

## 🔐 Login to Your App

On your live website:

- **Email:** `admin@hostelos.local`
- **Password:** `ChangeMe123!`

---

## 🐛 If Something Goes Wrong

**Problem: "Something went wrong"**

1. Go to **Web** tab
2. Scroll to **"Log files"**
3. Click: **"error.log"**
4. Look at the last few lines - they show the error
5. Share the error with me and I'll help!

**Problem: "ImportError" or "ModuleNotFoundError"**

Go to Consoles → Bash:
```bash
cd ~/hostelos
source venv/bin/activate
pip install -r requirements.txt
```

Then go to Web tab → Click Reload button

---

## ✅ SUCCESS CHECKLIST

- [ ] Created PythonAnywhere account
- [ ] Opened Bash console
- [ ] Cloned git repository
- [ ] Installed requirements (5 min wait)
- [ ] Created MySQL database
- [ ] Created .env file with your details
- [ ] Ran init_db.py successfully
- [ ] Ran seed.py successfully
- [ ] Created web app
- [ ] Set virtualenv path
- [ ] Edited WSGI file with your username
- [ ] Clicked Reload button
- [ ] Visited your live URL
- [ ] Logged in successfully

---

## 🎉 You're Done!

**Your live app:** `https://yourusername.pythonanywhere.com`

Share this URL with anyone - it works 24/7!

**Need help?** Tell me which step you're stuck on and what you see on screen.
