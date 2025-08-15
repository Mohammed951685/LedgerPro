import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration class"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-super-secret-key-change-this-in-production')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///ledgerpro.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # File upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = 'uploads'
    
    # Session settings
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour
    
    # Company settings
    COMPANY_NAME = os.getenv('COMPANY_NAME', 'LedgerPro')
    COMPANY_ADDRESS = os.getenv('COMPANY_ADDRESS', 'الرياض، المملكة العربية السعودية')
    COMPANY_PHONE = os.getenv('COMPANY_PHONE', '+966-11-123-4567')
    COMPANY_EMAIL = os.getenv('COMPANY_EMAIL', 'info@ledgerpro.com')
    
    # Tax settings
    DEFAULT_TAX_RATE = float(os.getenv('DEFAULT_TAX_RATE', '15.0'))
    DEFAULT_CURRENCY = os.getenv('DEFAULT_CURRENCY', 'ريال')

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'
    SESSION_COOKIE_SECURE = True

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
} 