# Manual Deployment Steps - Do This Now

## ✅ flyctl is already installed!

Just run these commands in PowerShell:

## Step 1: Add flyctl to PATH (this session only)
```powershell
$env:Path += ";$env:USERPROFILE\.fly\bin"
cd "c:\Users\rames\OneDrive\Desktop\B-Tech Projects\Chowdary 3"
```

## Step 2: Login to Fly.io
```powershell
flyctl auth login
```
- This will open your browser
- Sign in or create account (free)
- Requires credit card but won't charge in free tier

## Step 3: Create PostgreSQL Database
```powershell
flyctl postgres create --name campus-manager-db --region sin --initial-cluster-size 1
```
- Choose: Development (single node, free)
- Region: Singapore (sin)

## Step 4: Launch App
```powershell
flyctl launch --no-deploy
```
- When asked "App name": campus-manager (or choose your own)
- When asked "Region": Singapore (sin)
- When asked "Setup Postgres?": NO (we already did)
- When asked "Deploy now?": NO

## Step 5: Attach Database
```powershell
flyctl postgres attach campus-manager-db --app campus-manager
```

## Step 6: Set Secrets
```powershell
# Generate random secret key
flyctl secrets set SECRET_KEY="$((-join ((65..90) + (97..122) + (48..57) | Get-Random -Count 32 | % {[char]$_})))" --app campus-manager

# Set email password
flyctl secrets set MAIL_PASSWORD="bskWqvs83Dz34hj" --app campus-manager
```

## Step 7: Deploy!
```powershell
flyctl deploy
```
Wait 2-3 minutes for build and deployment.

## Step 8: Open App
```powershell
flyctl open
```

## Step 9: Check Logs
```powershell
flyctl logs
```
Look for: "✅ Database initialized successfully!"

---

## Login Credentials
- **Admin**: admin@hostelos.com / admin123
- **Warden**: warden@hostelos.com / warden123
- **Security**: security@hostelos.com / security123
- **Mess**: mess@hostelos.com / mess123
- **Sports**: sports@hostelos.com / sports123

---

## If Something Goes Wrong

### View logs
```powershell
flyctl logs
```

### Check status
```powershell
flyctl status
```

### Restart app
```powershell
flyctl apps restart campus-manager
```

### View all apps
```powershell
flyctl apps list
```

### Delete and start over
```powershell
flyctl apps destroy campus-manager
flyctl postgres destroy campus-manager-db
# Then start from Step 3 again
```

---

## Alternative: Run the Automated Script

If you prefer, restart PowerShell **as Administrator** and run:
```powershell
cd "c:\Users\rames\OneDrive\Desktop\B-Tech Projects\Chowdary 3"
.\deploy_to_fly.ps1
```

The script will handle everything automatically!
