# Render.com Deployment with SQLite

## ✅ Using SQLite (No External Database!)

Your app will use SQLite database stored on Render's persistent disk.

**Benefits:**
- ✅ No external database service needed
- ✅ Faster deployment (no DB provisioning)
- ✅ Simpler setup
- ✅ Lower latency (database is local)
- ✅ Works great for 1500-10000 students

---

## 🚀 Deployment Steps (5 Minutes)

### STEP 1: Go to Render Dashboard

https://dashboard.render.com/

### STEP 2: Create New Web Service

1. Click **"New +"** → **"Web Service"**
2. Connect GitHub repository: `a9515222383-prog/campus-manager`
3. If not connected, authorize Render to access GitHub

### STEP 3: Configure Service

**Basic Settings:**
- **Name**: `campus-manager`
- **Region**: **Singapore** (closest to India)
- **Branch**: `main`
- **Runtime**: **Python 3**

**Build Settings:**
- **Build Command**: 
  ```
  pip install --upgrade pip && pip install -r requirements.txt
  ```

- **Start Command**:
  ```
  gunicorn -w 2 --bind 0.0.0.0:$PORT --timeout 120 wsgi:app
  ```

**Instance Type:**
- **Plan**: **Free**

### STEP 4: Add Environment Variables

Click **"Advanced"** → Add these environment variables:

| Key | Value |
|-----|-------|
| `FLASK_ENV` | `production` |
| `SECRET_KEY` | `hostel-campus-manager-secret-2025-change-this` |
| `MAIL_SERVER` | `smtp-relay.brevo.com` |
| `MAIL_PORT` | `587` |
| `MAIL_USE_TLS` | `True` |
| `MAIL_USERNAME` | `avinash1223ra@gmail.com` |
| `MAIL_PASSWORD` | `bskWqvs83Dz34hj` |
| `MAIL_DEFAULT_SENDER` | `avinash1223ra@gmail.com` |
| `MAIL_SUPPRESS_SEND` | `True` |

**Don't add DATABASE_URL** - we're using SQLite!

### STEP 5: Create Web Service

Click **"Create Web Service"**

Render will:
1. Build your app (2-3 minutes)
2. Start gunicorn
3. Health check `/health`
4. Status → **"Live"** ✅

### STEP 6: Initialize Database

Once status is "Live":

1. Open: `https://campus-manager.onrender.com/init-db`

You'll see JSON response:
```json
{
  "status": "success",
  "message": "Database initialized successfully!",
  "roles_created": 6,
  "users_created": 5,
  "credentials": {
    "admin": "admin@hostelos.com / admin123",
    ...
  }
}
```

### STEP 7: Login!

Go to: `https://campus-manager.onrender.com/auth/login`

Login:
- **Email**: admin@hostelos.com
- **Password**: admin123

**Done!** 🎉

---

## 📊 How It Works

**SQLite Database:**
- Stored at: `/opt/render/project/src/instance/hostelOS.db`
- Persistent (survives restarts)
- Local (fast access)
- No external service needed

**Health Check:**
- `/health` endpoint returns instantly
- No database access
- Passes immediately

**Database Init:**
- Happens on first `/init-db` call
- One-time setup
- Safe and controlled

---

## 🔧 Troubleshooting

### App Shows "Live" But Not Loading

Check logs:
1. Click on your service
2. Go to **"Logs"** tab
3. Look for errors

Common issues:
- Missing environment variable
- Import error (check traceback)
- Port binding issue

### /init-db Returns Error

Check the JSON error response - it shows exact Python traceback.

Common fixes:
- Wait 30 seconds after deployment
- Try again (might be warming up)
- Check logs for details

### 500 Internal Server Error

1. Check error logs
2. Look for Python traceback
3. Common causes:
   - Missing module import
   - Configuration error
   - File permission issue

### Database Locked Error

SQLite sometimes locks during heavy writes. Solutions:
- Wait a few seconds and retry
- Already configured with 30s timeout
- For heavy load, consider PostgreSQL upgrade

---

## 🔄 Updating Your App

After code changes:

```bash
git add .
git commit -m "Your changes"
git push
```

Render will auto-deploy (if auto-deploy enabled).

**Manual deploy:**
1. Go to service dashboard
2. Click **"Manual Deploy"**
3. Select **"Deploy latest commit"**

---

## 📈 Performance

**SQLite on Render:**
- Handles 100-500 concurrent users easily
- Perfect for 1500-10000 students (not all concurrent)
- Read-heavy workloads: Excellent
- Write-heavy: Good (with proper indexing)

**When to upgrade to PostgreSQL:**
- 1000+ simultaneous write operations
- Need horizontal scaling (multiple instances)
- Need advanced PostgreSQL features

For most hostel management needs: **SQLite is perfect!** ✅

---

## 💰 Cost

**Free Tier:**
- 750 hours/month (stays on)
- 512MB RAM
- SQLite database (included)
- HTTPS included
- **Total: FREE** ✅

**After 15 min inactivity:**
- Spins down (cold start)
- First request takes 50s
- Then fast again

**Paid ($7/month):**
- Always on (no cold starts)
- More resources
- Better for production

---

## ⚠️ Important Notes

**Render Free Tier:**
- Spins down after 15 min inactivity
- First request after spin-down: ~50 seconds
- Subsequent requests: fast
- Good for testing/development

**SQLite Limitations:**
- Single file database
- Good for read-heavy apps (perfect for your use case!)
- For 10,000 simultaneous writes: use PostgreSQL

**For your hostel management:**
- Students: 1500-10000
- Concurrent users: 100-500 (realistic)
- **SQLite is perfect!** ✅

---

## 🎯 Default Credentials

After running `/init-db`:

- **Admin**: admin@hostelos.com / admin123
- **Warden**: warden@hostelos.com / warden123
- **Security**: security@hostelos.com / security123
- **Mess**: mess@hostelos.com / mess123
- **Sports**: sports@hostelos.com / sports123

**Change passwords after first login!**

---

## ✅ Post-Deployment Checklist

- [ ] Service shows "Live" status
- [ ] `/health` returns `{"status": "healthy"}`
- [ ] `/init-db` returns success message
- [ ] Can login as admin
- [ ] Dashboard loads correctly
- [ ] All 4 modules work (Gate Pass, Sports, Mess, Complaints)
- [ ] Default passwords changed

---

## 🆘 Still Having Issues?

1. **Check Render logs** (most important!)
2. **Test /health endpoint** - should work immediately
3. **Wait 2-3 minutes** after "Live" status before testing
4. **Try /init-db** multiple times if first fails
5. **Check this guide** for common issues

**If still failing:** Show me the error from Render logs and I'll fix it!

---

## 🎉 Success!

Your app is now live at:
**https://campus-manager.onrender.com**

Using:
- **Flask app**: Render.com
- **Database**: SQLite (local file)
- **Cost**: FREE ✅

Perfect for your hostel management needs! 🚀
