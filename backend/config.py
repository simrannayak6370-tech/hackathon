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
        # US Cities
        "New York": {"lat": 40.7128, "lng": -74.0060, "zoom": 12},
        "Los Angeles": {"lat": 34.0522, "lng": -118.2437, "zoom": 11},
        "Chicago": {"lat": 41.8781, "lng": -87.6298, "zoom": 11},
        "San Francisco": {"lat": 37.7749, "lng": -122.4194, "zoom": 12},
        "Seattle": {"lat": 47.6062, "lng": -122.3321, "zoom": 12},
        
        # Odisha Cities, India
        "Bhubaneswar": {"lat": 20.2961, "lng": 85.8245, "zoom": 12},
        "Cuttack": {"lat": 20.4625, "lng": 85.8830, "zoom": 12},
        "Rourkela": {"lat": 22.2496, "lng": 84.8821, "zoom": 12},
        "Berhampur": {"lat": 19.3149, "lng": 84.7941, "zoom": 12},
        "Sambalpur": {"lat": 21.4433, "lng": 83.9667, "zoom": 12},
        "Puri": {"lat": 19.8134, "lng": 85.8314, "zoom": 13},
        "Balasore": {"lat": 21.4950, "lng": 86.9318, "zoom": 12},
        "Bhadrak": {"lat": 21.0588, "lng": 86.5148, "zoom": 12},
        
        # Other Indian Cities
        "Mumbai": {"lat": 19.0760, "lng": 72.8777, "zoom": 11},
        "Delhi": {"lat": 28.7041, "lng": 77.1025, "zoom": 11},
        "Bangalore": {"lat": 12.9716, "lng": 77.5946, "zoom": 11},
        "Chennai": {"lat": 13.0827, "lng": 80.2707, "zoom": 11},
        "Kolkata": {"lat": 22.5726, "lng": 88.3639, "zoom": 11},
        "Hyderabad": {"lat": 17.3850, "lng": 78.4867, "zoom": 11},
        "Pune": {"lat": 18.5204, "lng": 73.8567, "zoom": 12}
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
