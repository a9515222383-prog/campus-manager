# Hostel Management System - Render Deployment Guide

## Prerequisites
1. GitHub account with the repository pushed
2. Render account (sign up at https://render.com - it's free!)

## Step-by-Step Deployment

### Step 1: Sign Up / Login to Render
1. Go to https://render.com
2. Click "Get Started" or "Sign In"
3. Sign up with your GitHub account (recommended for easy deployment)

### Step 2: Create a New Web Service
1. After logging in, click **"New +"** button in the top right
2. Select **"Web Service"**
3. Connect your GitHub repository:
   - Click "Connect account" if not connected
   - Find and select your repository: `avi3221ra-max/hostelos`
   - Click "Connect"

### Step 3: Configure the Web Service

Fill in the following details:

**Basic Settings:**
- **Name**: `hostelos` (or any name you prefer)
- **Region**: Choose closest to your users (e.g., Ohio, Oregon, Singapore)
- **Branch**: `main`
- **Root Directory**: Leave empty
- **Runtime**: `Python 3`
- **Build Command**: 
  ```bash
  pip install -r requirements-prod.txt && chmod +x build.sh && ./build.sh
  ```
- **Start Command**: 
  ```bash
  gunicorn app:app
  ```

**Instance Type:**
- Select **"Free"** (Free tier includes 750 hours/month)

### Step 4: Create PostgreSQL Database
1. In Render Dashboard, click **"New +"** again
2. Select **"PostgreSQL"**
3. Configure:
   - **Name**: `hostelos-db`
   - **Database**: `hostelos`
   - **User**: `hostelos_user` (or leave default)
   - **Region**: Same as your web service
   - **Plan**: **Free**
4. Click **"Create Database"**
5. Wait for database to be created (1-2 minutes)
6. Copy the **Internal Database URL** (starts with `postgres://`)

### Step 5: Configure Environment Variables

Go back to your Web Service settings and add these environment variables:

**Required Variables:**

| Key | Value | Notes |
|-----|-------|-------|
| `FLASK_ENV` | `production` | Sets production mode |
| `SECRET_KEY` | Generate a random string | Use: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `DATABASE_URL` | Paste the Internal Database URL from Step 4 | From PostgreSQL database |

**Optional Variables (Add these when ready):**

| Key | Value | Notes |
|-----|-------|-------|
| `BASE_URL` | `https://your-app-name.onrender.com` | Your Render app URL |
| `SMS_ENABLED` | `true` | Enable SMS features |
| `TWILIO_ACCOUNT_SID` | Your Twilio SID | From Twilio dashboard |
| `TWILIO_AUTH_TOKEN` | Your Twilio token | From Twilio dashboard |
| `TWILIO_PHONE_NUMBER` | Your Twilio number | Format: +1234567890 |
| `RAZORPAY_KEY_ID` | Your Razorpay key | From Razorpay dashboard |
| `RAZORPAY_KEY_SECRET` | Your Razorpay secret | From Razorpay dashboard |
| `MAIL_SERVER` | `smtp.gmail.com` | For Gmail |
| `MAIL_PORT` | `587` | SMTP port |
| `MAIL_USERNAME` | Your email | Email for sending |
| `MAIL_PASSWORD` | App password | Gmail app password |
| `MAIL_USE_TLS` | `true` | Enable TLS |

### Step 6: Deploy!

1. Click **"Create Web Service"** at the bottom
2. Render will automatically:
   - Pull your code from GitHub
   - Install dependencies
   - Run the build script
   - Initialize the database
   - Start your application
3. Wait 5-10 minutes for first deployment
4. Watch the logs to see progress

### Step 7: Access Your Application

Once deployment succeeds:
1. You'll see: **"Your service is live 🎉"**
2. Click the URL (e.g., `https://hostelos.onrender.com`)
3. Your app is now live!

## Post-Deployment Setup

### Create Admin User
Run this command in Render Shell (Dashboard → Service → Shell):

```python
from app import create_app, db
from app.models.user import User
from werkzeug.security import generate_password_hash

app = create_app('production')
with app.app_context():
    admin = User(
        username='admin',
        email='admin@hostelos.com',
        password_hash=generate_password_hash('admin123'),
        role='admin',
        full_name='System Administrator'
    )
    db.session.add(admin)
    db.session.commit()
    print('Admin user created!')
```

### Default Login Credentials
- **Username**: `admin`
- **Password**: `admin123`
- **⚠️ CHANGE THIS IMMEDIATELY AFTER FIRST LOGIN!**

## Common Issues & Solutions

### Issue 1: Database Connection Error
**Error**: `DATABASE_URL environment variable is not set`
**Solution**: Make sure you added the DATABASE_URL in environment variables

### Issue 2: Build Failed
**Error**: `pip install failed`
**Solution**: 
- Check if `requirements-prod.txt` exists
- Try using `requirements.txt` in build command if prod version fails

### Issue 3: Application Crashes
**Error**: `Application failed to start`
**Solution**: 
- Check logs in Render dashboard
- Verify all required environment variables are set
- Make sure SECRET_KEY is set

### Issue 4: Static Files Not Loading
**Solution**: Flask serves static files automatically, but check:
- CSS/JS paths are correct in templates
- Using `url_for('static', filename='...')` in templates

## Automatic Deployments

Render automatically deploys when you push to GitHub:
1. Make changes locally
2. Commit and push to GitHub
3. Render detects changes and redeploys automatically
4. Watch deployment progress in Render dashboard

## Free Tier Limitations

- **Web Service**: Spins down after 15 minutes of inactivity
- **Database**: 1GB storage, 100 connections
- **First request after spin-down**: May take 30-50 seconds
- **Upgrade to Starter Plan ($7/month)** to keep service always running

## Monitoring

### View Logs
- Go to Render Dashboard
- Click your service
- Click "Logs" tab
- View real-time application logs

### View Metrics
- CPU usage
- Memory usage
- Request count
- Response times

## Upgrading Plans

If you need better performance:
1. Web Service: $7/month (Starter) - Always running
2. Database: $7/month (Starter) - 10GB storage
3. No credit card required for free tier!

## Support

- Render Docs: https://render.com/docs
- Render Community: https://community.render.com

## Backup Your Database

Regular backups recommended:
1. Go to PostgreSQL service
2. Click "Backup" tab
3. Create manual backup
4. Free tier: Manual backups only

---

## Quick Reference Commands

### Generate Secret Key
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### Access Render Shell
Dashboard → Service → Shell (run Python commands)

### View Database
Use TablePlus, DBeaver, or pgAdmin with connection string from Render

---

**🎉 That's it! Your Hostel Management System should now be live on Render!**

**Live URL**: `https://your-app-name.onrender.com`

Change `your-app-name` to whatever name you chose in Step 3.
