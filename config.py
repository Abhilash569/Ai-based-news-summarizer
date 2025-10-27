"""Configuration module for SmartNews Flask application."""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class that reads environment variables."""
    
    # Flask configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
    
    # Database configuration
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///smartnews.db')
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # News API configuration
    NEWS_API_KEY = os.environ.get('NEWS_API_KEY')
    NEWS_API_ENDPOINT = os.environ.get('NEWS_API_ENDPOINT', 'https://newsapi.org/v2/top-headlines')
    DEFAULT_COUNTRY = os.environ.get('DEFAULT_COUNTRY', 'us')
    NEWS_SOURCES = os.environ.get('NEWS_SOURCES', '')  # Optional: specific sources
    
    # Scheduler configuration
    FETCH_INTERVAL_MINUTES = int(os.environ.get('FETCH_INTERVAL_MINUTES', 30))
    
    # API security
    REFRESH_TOKEN = os.environ.get('REFRESH_TOKEN', 'changeme')
    
    # Summarization configuration
    USE_SMALL_MODEL = os.environ.get('USE_SMALL_MODEL', 'true').lower() == 'true'
    
    @classmethod
    def validate_config(cls):
        """Validate required configuration values."""
        if not cls.NEWS_API_KEY:
            raise ValueError("NEWS_API_KEY environment variable is required")
        
        if cls.NEWS_API_KEY == 'your_newsapi_key_here':
            raise ValueError("Please set a valid NEWS_API_KEY in your .env file")