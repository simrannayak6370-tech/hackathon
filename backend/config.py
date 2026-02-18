"""
Configuration file for UrbanFlow AI Traffic Prediction System
Contains all configuration settings for the application.
"""

import os


class Config:
    """Base configuration class."""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY', 'urbanflow-ai-secret-key-2024')
    DEBUG = True
    TESTING = False
    
    # Database settings
    DATABASE_PATH = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 
        'data', 
        'traffic_history.db'
    )
    
    # Model settings
    MODEL_PATH = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'backend',
        'models',
        'traffic_model.h5'
    )
    
    # API settings
    API_RATE_LIMIT = 100  # requests per minute
    
    # Traffic prediction settings
    PREDICTION_HOURS = 3  # Predict up to 3 hours ahead
    HISTORICAL_DATA_DAYS = 30  # Days of historical data to use
    
    # Route optimization settings
    MAX_ROUTE_ALTERNATIVES = 3
    ROUTE_CACHE_DURATION = 300  # seconds
    
    # City settings (default: New York)
    DEFAULT_CITY = "New York"
    CITY_COORDINATES = {
        "New York": {"lat": 40.7128, "lng": -74.0060, "zoom": 12},
        "Los Angeles": {"lat": 34.0522, "lng": -118.2437, "zoom": 11},
        "Chicago": {"lat": 41.8781, "lng": -87.6298, "zoom": 11},
        "San Francisco": {"lat": 37.7749, "lng": -122.4194, "zoom": 12},
        "Seattle": {"lat": 47.6062, "lng": -122.3321, "zoom": 12}
    }
    
    # Simulation settings
    TRAFFIC_UPDATE_INTERVAL = 30  # seconds
    WEATHER_UPDATE_INTERVAL = 300  # seconds (5 minutes)


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    DATABASE_PATH = ':memory:'


# Configuration dictionary for easy switching
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
