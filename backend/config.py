# Backend Configuration
import os
from urllib.parse import quote_plus

class Config:
    """Base configuration class"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database Configuration
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = int(os.environ.get('DB_PORT', 3306))
    DB_USERNAME = os.environ.get('DB_USERNAME', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME', '')
    
    # Gemini AI Configuration
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
    
    # Flask Configuration
    DEBUG = False
    TESTING = False
    
    # CORS Configuration
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:3000').split(',')
    
    # Session Configuration
    SESSION_TIMEOUT = int(os.environ.get('SESSION_TIMEOUT', 3600))  # 1 hour
    
    @staticmethod
    def get_database_url(host=None, port=None, username=None, password=None, database=None):
        """Generate database URL with proper encoding"""
        host = host or Config.DB_HOST
        port = port or Config.DB_PORT
        username = username or Config.DB_USERNAME
        password = password or Config.DB_PASSWORD
        
        # URL encode credentials
        encoded_username = quote_plus(str(username))
        encoded_password = quote_plus(str(password)) if password else ''
        
        if database:
            if encoded_password:
                return f"mysql+pymysql://{encoded_username}:{encoded_password}@{host}:{port}/{database}"
            else:
                return f"mysql+pymysql://{encoded_username}@{host}:{port}/{database}"
        else:
            if encoded_password:
                return f"mysql+pymysql://{encoded_username}:{encoded_password}@{host}:{port}"
            else:
                return f"mysql+pymysql://{encoded_username}@{host}:{port}"

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    ENV = 'development'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    ENV = 'production'
    
    # Override with secure defaults for production
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError("SECRET_KEY must be set in production")

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    ENV = 'testing'
    
    # Use in-memory database for testing
    DB_HOST = 'localhost'
    DB_NAME = 'test_db'

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
