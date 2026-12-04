# 🚀 Deploy Campus Manager to Fly.io - Quick Start

## ✅ Why Fly.io is Better for Your App

| Feature | Fly.io | Railway | Render |
|---------|--------|---------|--------|
| **Deploy Speed** | ⚡ 1-2 min | ⚡ 1-2 min | 🐌 3-4 min |
| **Cold Starts** | ✅ None | ✅ None | ❌ Yes (free tier) |
| **Region** | 🇮🇳 Singapore (close to India) | 🇺🇸 US only | 🇺🇸 US/EU |
| **Database** | ✅ Free PostgreSQL 1GB | ✅ All types | ✅ PostgreSQL |
| **Free Credit** | 💰 $5/month | 💰 $5/month | ⏰ 750 hours |
| **Scale Support** | 🎯 Excellent (10K+ students) | 🎯 Good | 🎯 Good |
| **Setup Time** | ⏱️ 5 minutes | ⏱️ 5 minutes | ⏱️ 10 minutes |

## 📋 Prerequisites (5 minutes)

1. **Sign up for Fly.io**: https://fly.io/app/sign-up
   - Free account
   - Credit card required (won't charge within free tier)
   - $5 free credit monthly

2. **Install flyctl CLI**:
   ```powershell
   # Open PowerShell as Administrator and run:
   iwr https://fly.io/install.ps1 -useb | iex
   ```

3. **Restart PowerShell** after installation

## 🎯 Automated Deployment (1-Click)

### Option 1: Use the Automated Script (EASIEST)

```powershell
# Navigate to project
cd "c:\Users\rames\OneDrive\Desktop\B-Tech Projects\Chowdary 3"

# Run automated deployment
.\deploy_to_fly.ps1
```

**That's it!** The script will:
- ✅ Check if flyctl is installed
- ✅ Login to Fly.io
- ✅ Create PostgreSQL database
- ✅ Create and configure the app
- ✅ Set all environment variables
- ✅ Deploy your application
- ✅ Open it in your browser

**Total time: 3-5 minutes**

---

### Option 2: Manual Deployment (Step-by-Step)

If you prefer to run commands manually:

```bash
# 1. Login to Fly.io
flyctl auth login

# 2. Create PostgreSQL database (1GB free)
flyctl postgres create --name campus-manager-db --region sin --initial-cluster-size 1

# 3. Launch the app
flyctl launch --no-deploy

# 4. Attach database to app
flyctl postgres attach campus-manager-db --app campus-manager

# 5. Set secrets
flyctl secrets set SECRET_KEY="your-random-secret-key-change-this-12345"
flyctl secrets set MAIL_PASSWORD="bskWqvs83Dz34hj"

# 6. Deploy!
flyctl deploy

# 7. Open in browser
flyctl open
```

**Total time: 5-7 minutes**

---

## 🔐 Default Login Credentials

Once deployed, test at: `https://campus-manager.fly.dev/auth/login`

| Role | Email | Password |
|------|-------|----------|
| **Admin** | admin@hostelos.com | admin123 |
| **Warden** | warden@hostelos.com | warden123 |
| **Gate Security** | security@hostelos.com | security123 |
| **Mess Manager** | mess@hostelos.com | mess123 |
| **Sports Incharge** | sports@hostelos.com | sports123 |

---

## 🛠️ Useful Commands After Deployment

```bash
# View real-time logs
flyctl logs

# Check app status
flyctl status

# Restart app
flyctl apps restart

# Scale for more students (1GB RAM)
flyctl scale memory 1024

# Add more machines (horizontal scaling)
flyctl scale count 2

# SSH into container
flyctl ssh console

# View database info
flyctl postgres db list -a campus-manager-db
```

---

## 📊 Performance for 10,000 Students

### Current Setup (Free Tier)
- **512MB RAM, 1 CPU** - Good for 500-1000 students
- **Cost**: Free ($5 credit covers it)

### Recommended for 10,000 Students
```bash
# Upgrade memory to 1GB
flyctl scale memory 1024

# Add 2 machines for load balancing
flyctl scale count 2

# Cost: ~$15/month
```

---

## 🔥 Troubleshooting

### App not starting?
```bash
# Check logs
flyctl logs

# Common fixes:
# 1. Database not attached: flyctl postgres attach campus-manager-db
# 2. Missing secrets: flyctl secrets list
# 3. Wrong region: Use 'sin' for Singapore
```

### Slow performance?
```bash
# Increase memory
flyctl scale memory 1024

# Add more workers in Dockerfile (line 32):
# Change: -w 2  to  -w 4
# Then: flyctl deploy
```

### Database issues?
```bash
# Connect to database
flyctl postgres connect -a campus-manager-db

# Check tables:
# \dt
# SELECT * FROM users;
```

---

## 🚀 Deployment Complete Checklist

After running `deploy_to_fly.ps1` or manual deployment:

- [ ] App deployed successfully (no errors in logs)
- [ ] Database initialized (5 users created)
- [ ] Login page loads at `/auth/login`
- [ ] Can login as admin (admin@hostelos.com / admin123)
- [ ] Dashboard shows correct role
- [ ] All 4 modules accessible (Gate Pass, Sports, Mess, Complaints)

---

## 💡 Next Steps

1. **Test All Features**:
   - Login with all 5 roles
   - Create a student account
   - Test gate pass scanning
   - Book a sports facility
   - Submit a complaint
   - Check mess menu

2. **Configure Domain** (Optional):
   ```bash
   flyctl certs add yourdomain.com
   ```

3. **Enable Email** (When ready):
   ```bash
   flyctl secrets set MAIL_SUPPRESS_SEND="False"
   ```

4. **Monitor Performance**:
   ```bash
   flyctl metrics
   flyctl status --all
   ```

5. **Scale When Needed**:
   - 1000 students: Default (512MB)
   - 5000 students: 1GB RAM (`flyctl scale memory 1024`)
   - 10000 students: 2 machines, 1GB each (`flyctl scale count 2`)

---

## 📞 Need Help?

- **Deployment Guide**: Read `FLY_DEPLOYMENT_GUIDE.md`
- **Fly.io Docs**: https://fly.io/docs/
- **Community Forum**: https://community.fly.io/
- **Check Logs**: `flyctl logs`

---

## 🎉 Ready to Deploy?

Run this command now:

```powershell
cd "c:\Users\rames\OneDrive\Desktop\B-Tech Projects\Chowdary 3"
.\deploy_to_fly.ps1
```

Your app will be live in 3-5 minutes! 🚀
