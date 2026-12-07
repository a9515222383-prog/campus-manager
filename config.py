import os
from datetime import timedelta


class BaseConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # Session
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = False  # Set True in production

    # Mail Configuration - Optional
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "localhost")
    MAIL_PORT = int(os.environ.get("MAIL_PORT") or 587)
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "false").lower() in ["true", "1", "yes"]
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", "HostelOS <noreply@hostelos.local>")
    
    # Disable email if not properly configured
    MAIL_SUPPRESS_SEND = True  # Temporarily disable all emails to fix 500 error

    # Uploads
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "instance/uploads")
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 10 * 1024 * 1024))
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf", "doc", "docx"}

    # SMS Configuration
    SMS_ENABLED = os.environ.get("SMS_ENABLED", "false").lower() == "true"
    SMS_PROVIDER = os.environ.get("SMS_PROVIDER", "twilio")  # twilio, aws_sns
    # Twilio settings
    TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_NUMBER = os.environ.get("TWILIO_PHONE_NUMBER")
    # AWS SNS settings
    AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
    AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")

    # Razorpay Payment Gateway Configuration
    RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID")
    RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET")
    RAZORPAY_WEBHOOK_SECRET = os.environ.get("RAZORPAY_WEBHOOK_SECRET")
    BASE_URL = os.environ.get("BASE_URL", "http://localhost:5000")  # Your application URL

    # Rate limiting
    RATELIMIT_STORAGE_URL = os.environ.get("RATELIMIT_STORAGE_URL", "memory://")
    RATELIMIT_DEFAULT = "200 per day;50 per hour"


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    # Use absolute path so SQLite works regardless of cwd
    _db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance", "hostelOS.db")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", f"sqlite:///{_db_path}")
    SQLALCHEMY_ECHO = False


class TestingConfig(BaseConfig):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ECHO = False
    MAIL_SUPPRESS_SEND = True
    RATELIMIT_ENABLED = False


class ProductionConfig(BaseConfig):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    
    # Database configuration
    # If DATABASE_URL is set, use it (PostgreSQL/MySQL)
    # Otherwise use SQLite (for platforms like Render that support persistent disk)
    _db_url = os.environ.get("DATABASE_URL", "")
    
    if _db_url:
        # Fix for PostgreSQL URL (Render/Heroku use postgres://, SQLAlchemy needs postgresql://)
        if _db_url.startswith("postgres://"):
            _db_url = _db_url.replace("postgres://", "postgresql://", 1)
        SQLALCHEMY_DATABASE_URI = _db_url
        # PostgreSQL-specific settings
        SQLALCHEMY_ENGINE_OPTIONS = {}
    else:
        # Use SQLite for production (stored on persistent disk)
        # Render provides /opt/render/project/src as persistent storage
        import os
        _base_dir = os.path.abspath(os.path.dirname(__file__))
        _db_path = os.path.join(_base_dir, "instance", "hostelOS.db")
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{_db_path}"
        # SQLite specific settings for better concurrency
        SQLALCHEMY_ENGINE_OPTIONS = {
            "connect_args": {
                "timeout": 30,  # Wait up to 30 seconds for lock
                "check_same_thread": False,  # Allow multiple threads
            }
        }

    @classmethod
    def init_app(cls, app):
        # Log to stderr in production
        import logging
        from logging import StreamHandler
        handler = StreamHandler()
        handler.setLevel(logging.WARNING)
        app.logger.addHandler(handler)


config = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
