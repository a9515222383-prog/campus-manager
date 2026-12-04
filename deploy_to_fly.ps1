# Fly.io Deployment Script for Campus Manager
# Run this in PowerShell after installing flyctl

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "Campus Manager - Fly.io Deployment Script" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Check if flyctl is installed
Write-Host "Checking if flyctl is installed..." -ForegroundColor Yellow
$flyctl = Get-Command flyctl -ErrorAction SilentlyContinue

if (-not $flyctl) {
    Write-Host "❌ flyctl is not installed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Installing flyctl..." -ForegroundColor Yellow
    iwr https://fly.io/install.ps1 -useb | iex
    
    Write-Host ""
    Write-Host "✅ flyctl installed! Please restart PowerShell and run this script again." -ForegroundColor Green
    Write-Host "Press any key to exit..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit
}

Write-Host "✅ flyctl is installed" -ForegroundColor Green
Write-Host ""

# Check if logged in
Write-Host "Checking Fly.io authentication..." -ForegroundColor Yellow
$authCheck = flyctl auth whoami 2>&1

if ($authCheck -match "not logged in" -or $LASTEXITCODE -ne 0) {
    Write-Host "⚠️  Not logged in to Fly.io" -ForegroundColor Yellow
    Write-Host "Opening browser for login..." -ForegroundColor Yellow
    flyctl auth login
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Login failed!" -ForegroundColor Red
        exit 1
    }
}

Write-Host "✅ Logged in to Fly.io" -ForegroundColor Green
Write-Host ""

# Step 1: Create PostgreSQL database
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "STEP 1: Creating PostgreSQL Database" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

$dbExists = flyctl postgres list 2>&1 | Select-String "campus-manager-db"

if (-not $dbExists) {
    Write-Host "Creating PostgreSQL database in Singapore region..." -ForegroundColor Yellow
    flyctl postgres create --name campus-manager-db --region sin --initial-cluster-size 1
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Database creation failed!" -ForegroundColor Red
        exit 1
    }
    Write-Host "✅ Database created!" -ForegroundColor Green
} else {
    Write-Host "✅ Database already exists" -ForegroundColor Green
}
Write-Host ""

# Step 2: Launch application
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "STEP 2: Launching Application" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

$appExists = flyctl apps list 2>&1 | Select-String "campus-manager"

if (-not $appExists) {
    Write-Host "Launching app (using fly.toml configuration)..." -ForegroundColor Yellow
    flyctl launch --no-deploy
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ App launch failed!" -ForegroundColor Red
        exit 1
    }
    Write-Host "✅ App launched!" -ForegroundColor Green
} else {
    Write-Host "✅ App already exists" -ForegroundColor Green
}
Write-Host ""

# Step 3: Attach database
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "STEP 3: Attaching Database to App" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Attaching database to app..." -ForegroundColor Yellow
flyctl postgres attach campus-manager-db --app campus-manager 2>&1 | Out-Null

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Database attached!" -ForegroundColor Green
} else {
    Write-Host "⚠️  Database may already be attached (this is OK)" -ForegroundColor Yellow
}
Write-Host ""

# Step 4: Set secrets
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "STEP 4: Setting Environment Variables" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Setting SECRET_KEY..." -ForegroundColor Yellow
$secretKey = -join ((65..90) + (97..122) + (48..57) | Get-Random -Count 32 | ForEach-Object {[char]$_})
flyctl secrets set SECRET_KEY="$secretKey" --app campus-manager

Write-Host "Setting MAIL_PASSWORD..." -ForegroundColor Yellow
flyctl secrets set MAIL_PASSWORD="bskWqvs83Dz34hj" --app campus-manager

Write-Host "✅ Secrets configured!" -ForegroundColor Green
Write-Host ""

# Step 5: Deploy
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "STEP 5: Deploying Application" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Starting deployment (this will take 2-3 minutes)..." -ForegroundColor Yellow
Write-Host ""
flyctl deploy

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ Deployment failed! Check the errors above." -ForegroundColor Red
    Write-Host ""
    Write-Host "Troubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Check logs: flyctl logs" -ForegroundColor White
    Write-Host "2. Check status: flyctl status" -ForegroundColor White
    Write-Host "3. View guide: FLY_DEPLOYMENT_GUIDE.md" -ForegroundColor White
    exit 1
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Green
Write-Host "✅ DEPLOYMENT SUCCESSFUL!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""

# Get app info
$appInfo = flyctl info --app campus-manager 2>&1
Write-Host $appInfo
Write-Host ""

Write-Host "📝 Login Credentials:" -ForegroundColor Cyan
Write-Host "Admin:    admin@hostelos.com / admin123" -ForegroundColor White
Write-Host "Warden:   warden@hostelos.com / warden123" -ForegroundColor White
Write-Host "Security: security@hostelos.com / security123" -ForegroundColor White
Write-Host "Mess:     mess@hostelos.com / mess123" -ForegroundColor White
Write-Host "Sports:   sports@hostelos.com / sports123" -ForegroundColor White
Write-Host ""

Write-Host "🚀 Useful Commands:" -ForegroundColor Cyan
Write-Host "View logs:        flyctl logs" -ForegroundColor White
Write-Host "Check status:     flyctl status" -ForegroundColor White
Write-Host "Open in browser:  flyctl open" -ForegroundColor White
Write-Host "Restart app:      flyctl apps restart" -ForegroundColor White
Write-Host "Scale memory:     flyctl scale memory 1024" -ForegroundColor White
Write-Host ""

Write-Host "Opening app in browser..." -ForegroundColor Yellow
Start-Sleep -Seconds 3
flyctl open

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
