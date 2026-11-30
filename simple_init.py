"""Simple database initialization for Vercel"""
import os
os.environ['DATABASE_URL'] = 'postgresql://postgres:Avinash%401223@db.thjfawcjwxzqkivscwzm.supabase.co:5432/postgres'
os.environ['FLASK_ENV'] = 'production'
os.environ['SECRET_KEY'] = 'd9a5705d257a0a662bac80790031b4b5fc609fe27646f5506df4cb11edce2eb3'

from app import create_app, db
from werkzeug.security import generate_password_hash

print("Creating database tables...")
app = create_app('production')

with app.app_context():
    # Create all tables
    db.create_all()
    print("✅ Database tables created!")
    
    # Create admin user
    from app.models.user import User
    
    existing = User.query.filter_by(username='admin').first()
    if existing:
        print("⚠️  Admin already exists!")
    else:
        admin = User(
            username='admin',
            email='admin@hostelos.com',
            password_hash=generate_password_hash('admin123'),
            role='admin',
            full_name='System Administrator',
            is_active=True
        )
        db.session.add(admin)
        db.session.commit()
        print("✅ Admin user created!")
        print("\nLogin: admin / admin123")
        print("⚠️  Change password after first login!")
