# Railway Deployment Fix - January 2025

## Problem
Application was failing with "Application failed to respond" error because:
1. Database initialization scripts (`fix_database.py`, `fix_roles_display_name.py`) were running during startup
2. These scripts took too long (60-120 seconds)
3. Railway's healthcheck timed out before gunicorn could start accepting requests

## Solution
Moved database initialization to a background thread that runs AFTER the app starts:

### Changes Made:
1. **Procfile** - Simplified to just start gunicorn immediately:
   ```
   web: gunicorn -w 1 -b 0.0.0.0:$PORT "app:create_app('production')" --timeout 120 --log-level info --preload
   ```

2. **app/__init__.py** - Added background database initialization:
   - Creates tables if they don't exist
   - Creates default roles and users (admin, warden, gate_security, mess_manager, sports_incharge)
   - Fixes roles missing display_name
   - Runs in a daemon thread so it doesn't block startup

3. **railway.json** - Reduced healthcheck timeout to 120s, removed startCommand

## Expected Behavior
1. Railway starts the app → gunicorn starts immediately
2. Gunicorn passes healthcheck within 30-60 seconds
3. Database initialization happens in background (adds ~30-60 seconds)
4. App is fully functional once background init completes

## Default Login Credentials
- **Admin**: admin@hostelos.com / admin123
- **Warden**: warden@hostelos.com / warden123
- **Gate Security**: security@hostelos.com / security123
- **Mess Manager**: mess@hostelos.com / mess123
- **Sports Incharge**: sports@hostelos.com / sports123

## Environment Variables Needed in Railway
```
DATABASE_URL=<automatically set by Railway PostgreSQL>
SECRET_KEY=<your-secret-key-here>
FLASK_ENV=production
MAIL_SERVER=smtp-relay.brevo.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=avinash1223ra@gmail.com
MAIL_PASSWORD=bskWqvs83Dz34hj
MAIL_DEFAULT_SENDER=avinash1223ra@gmail.com
MAIL_SUPPRESS_SEND=True
```

## Deployment Steps
1. Commit: `54c6fd1` - Fix Railway startup timeout: Move DB init to background thread
2. Push to GitHub: https://github.com/a9515222383-prog/campus-manager
3. Railway will auto-deploy from GitHub
4. Wait 2-3 minutes for deployment
5. Check logs for "✅ Database initialized successfully!"
6. Test login at: https://your-app.railway.app/auth/login

## Monitoring
Check Railway logs for:
- ✅ Gunicorn starting: `Listening at: http://0.0.0.0:XXXX`
- ✅ Database init starting: `⚠️  Creating database tables...`
- ✅ Database init complete: `✅ Database initialized successfully!`
- ⚠️  Any errors during background init

## Rollback Plan
If this doesn't work, we can:
1. Use Railway's "Run Command" feature to initialize database separately
2. Create a one-time job/worker to run database initialization
3. Try increasing healthcheckTimeout to 300 seconds (not recommended)
