import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    """Base application configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-qams-super-secure-key-2026'
    
    # Database Configuration
    # Supports both PostgreSQL (primary) and SQLite (automatic fallback/development)
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if DATABASE_URL and DATABASE_URL.startswith('postgres://'):
        # Fix SQLAlchemy compatibility for postgres:// -> postgresql://
        DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
        
    SQLALCHEMY_DATABASE_URI = DATABASE_URL or f"sqlite:///{os.path.join(basedir, 'qams.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SHOW_DEMO_LOGINS = not os.environ.get('VERCEL')
    
    # Upload folder configuration
    UPLOAD_FOLDER = ('/tmp/uploads' if os.environ.get('VERCEL') else os.environ.get('UPLOAD_FOLDER') or os.path.join(basedir, 'uploads'))
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH') or (16 * 1024 * 1024)) # 16 MB max
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
    
    # Session Security
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # CSRF Protection
    WTF_CSRF_TIME_LIMIT = 3600

class TestConfig(Config):
    """Configuration used for automated testing."""
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
