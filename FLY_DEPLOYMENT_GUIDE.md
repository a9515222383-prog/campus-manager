# Fly.io Deployment Guide - Campus Manager

## Why Fly.io?
✅ **Fast deployments** - 1-2 minutes
✅ **Global CDN** - Deploy close to India (Singapore region)
✅ **Free tier** - $5 free credit monthly (enough for small apps)
✅ **PostgreSQL included** - Free 1GB database
✅ **No cold starts** - Keeps 1 machine always running
✅ **Great for Flask** - Full Python support, long-running processes

## Prerequisites
1. Install flyctl CLI: https://fly.io/docs/hands-on/install-flyctl/
   - Windows: `iwr https://fly.io/install.ps1 -useb | iex`
2. Sign up: https://fly.io/app/sign-up
3. Add credit card (required, but won't charge within free tier)

## Deployment Steps

### 1. Install Fly CLI
```powershell
# Windows PowerShell (Run as Administrator)
iwr https://fly.io/install.ps1 -useb | iex
```

### 2. Login to Fly.io
```bash
flyctl auth login
```

### 3. Create PostgreSQL Database
```bash
# Navigate to project directory
cd "c:\Users\rames\OneDrive\Desktop\B-Tech Projects\Chowdary 3"

# Create Postgres database (automatically creates DATABASE_URL)
flyctl postgres create --name campus-manager-db --region sin --initial-cluster-size 1
```

### 4. Launch Application
```bash
# This will use the existing fly.toml configuration
flyctl launch --no-deploy

# When prompted:
# - App name: campus-manager (or your choice)
# - Region: Singapore (sin) - closest to India
# - Would you like to set up a Postgresql database? NO (we already did)
# - Would you like to deploy now? NO
```

### 5. Attach Database to App
```bash
flyctl postgres attach campus-manager-db --app campus-manager
```

### 6. Set Environment Variables
```bash
# Set secret key (generate a random one)
flyctl secrets set SECRET_KEY="your-super-secret-random-key-here-change-this-123456789"

# Set email password
flyctl secrets set MAIL_PASSWORD="bskWqvs83Dz34hj"

# Optional: Enable email sending (currently disabled)
# flyctl secrets set MAIL_SUPPRESS_SEND="False"
```

### 7. Deploy Application
```bash
# First deployment
flyctl deploy

# Wait 2-3 minutes for build and deployment
```

### 8. Check Status
```bash
# Check if app is running
flyctl status

# View logs
flyctl logs

# Open in browser
flyctl open
```

## Default Login Credentials
Once deployed, login at: `https://campus-manager.fly.dev/auth/login`

- **Admin**: admin@hostelos.com / admin123
- **Warden**: warden@hostelos.com / warden123
- **Gate Security**: security@hostelos.com / security123
- **Mess Manager**: mess@hostelos.com / mess123
- **Sports Incharge**: sports@hostelos.com / sports123

## Useful Commands

### View Logs
```bash
# Real-time logs
flyctl logs

# Last 100 lines
flyctl logs --tail 100
```

### Scale Application
```bash
# Increase memory (if needed for 10,000 students)
flyctl scale memory 1024

# Add more machines (horizontal scaling)
flyctl scale count 2

# Check current scale
flyctl scale show
```

### Database Management
```bash
# Connect to database
flyctl postgres connect -a campus-manager-db

# View database credentials
flyctl postgres db list -a campus-manager-db
```

### SSH into Container
```bash
# SSH into running container
flyctl ssh console

# Run Python shell in container
flyctl ssh console -C "python"
```

### Restart Application
```bash
flyctl apps restart campus-manager
```

### Monitor Performance
```bash
# Check metrics
flyctl metrics

# Check VM status
flyctl status --all
```

## Troubleshooting

### App Not Starting
```bash
# Check logs for errors
flyctl logs

# Common issues:
# 1. DATABASE_URL not set - run: flyctl postgres attach
# 2. SECRET_KEY not set - run: flyctl secrets set SECRET_KEY="..."
# 3. Port mismatch - check Dockerfile uses PORT 8080
```

### Database Connection Error
```bash
# Verify DATABASE_URL is set
flyctl secrets list

# Reconnect database
flyctl postgres attach campus-manager-db --app campus-manager
```

### Slow Performance
```bash
# Increase memory
flyctl scale memory 1024

# Add more workers in Dockerfile (change -w 2 to -w 4)
# Then redeploy: flyctl deploy
```

### 502 Bad Gateway
```bash
# Check if app is healthy
flyctl status

# Restart app
flyctl apps restart

# Check health checks in fly.toml
```

## Cost Estimation

### Free Tier (Monthly)
- **$5 free credit** = Covers:
  - 1 shared-cpu VM (256MB RAM) - $1.94/mo
  - PostgreSQL 1GB - Free
  - 160GB bandwidth - Free
  - Total: ~$2/month (stays in free tier)

### For 10,000 Students (Paid)
- **2 VMs** (1GB RAM each): $15/mo
- **PostgreSQL 10GB**: $15/mo  
- **Bandwidth**: ~$2/mo
- **Total**: ~$32/month

## Security

### Environment Variables Set
- ✅ `DATABASE_URL` - Auto-set by Postgres attach
- ✅ `SECRET_KEY` - Set via flyctl secrets
- ✅ `FLASK_ENV=production` - Set in fly.toml
- ✅ `MAIL_PASSWORD` - Set via flyctl secrets
- ✅ All secrets encrypted at rest

### Best Practices
- Database runs in private network (not public)
- HTTPS enforced automatically
- Secrets managed via Fly.io vault (not in code)
- Non-root user in Docker container

## Updating Application

### After Code Changes
```bash
# 1. Commit changes to git
git add .
git commit -m "Your changes"

# 2. Deploy to Fly.io
flyctl deploy

# 3. Wait 1-2 minutes
# 4. Check logs: flyctl logs
```

### Zero-Downtime Deployment
```bash
# Increase to 2 machines for rolling deploys
flyctl scale count 2

# Now deployments will be zero-downtime
flyctl deploy
```

## Support & Resources
- **Fly.io Docs**: https://fly.io/docs/
- **Community Forum**: https://community.fly.io/
- **Status Page**: https://status.flyio.net/
- **Pricing**: https://fly.io/docs/about/pricing/

## Comparison with Other Platforms

| Feature | Fly.io | Railway | Render | Vercel |
|---------|--------|---------|--------|--------|
| Deploy Time | 1-2 min | 1-2 min | 3-4 min | N/A |
| Cold Starts | No | No | Yes (free) | Yes |
| Free Tier | $5 credit | $5 credit | 750 hrs | No Flask |
| Database | PostgreSQL | All types | PostgreSQL | External |
| Flask Support | ✅ Excellent | ✅ Good | ✅ Good | ❌ Poor |
| Region | Singapore | US/EU | US/EU | Global |
| Scale Support | ✅ Great | ✅ Good | ✅ Good | N/A |

## Next Steps
1. Install flyctl CLI
2. Run `flyctl auth login`
3. Run `flyctl postgres create --name campus-manager-db --region sin`
4. Run `flyctl launch --no-deploy`
5. Run `flyctl postgres attach campus-manager-db`
6. Run `flyctl secrets set SECRET_KEY="..."`
7. Run `flyctl deploy`
8. Test at `https://campus-manager.fly.dev/auth/login`
