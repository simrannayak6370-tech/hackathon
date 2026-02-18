"""
Intelligent Urban Traffic Prediction & Optimization System
Flask Backend Application

This is the main entry point for the traffic prediction system API.
It provides endpoints for:
- Current traffic data
- Traffic predictions (1-3 hours ahead)
- Route optimization
- Weather data
- Event information
- Dashboard metrics
"""

from flask import Flask
from flask_cors import CORS
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from routes.traffic import traffic_bp
from routes.route import route_bp
from routes.weather import weather_bp
from routes.events import events_bp


def create_app(config_class=Config):
    """Application factory pattern for creating the Flask app."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Enable CORS for frontend communication
    CORS(app, resources={r"/api/*": {"origins": "http://localhost:3000"}})
    
    # Register blueprints
    app.register_blueprint(traffic_bp, url_prefix='/api/traffic')
    app.register_blueprint(route_bp, url_prefix='/api/route')
    app.register_blueprint(weather_bp, url_prefix='/api/weather')
    app.register_blueprint(events_bp, url_prefix='/api/events')
    
    # Health check endpoint
    @app.route('/api/health')
    def health_check():
        return {
            'status': 'healthy',
            'service': 'UrbanFlow AI Traffic Prediction System',
            'version': '1.0.0'
        }
    
    @app.route('/')
    def index():
        return {
            'message': 'Welcome to UrbanFlow AI Traffic Prediction System',
            'docs': '/api/health',
            'endpoints': {
                'current_traffic': '/api/traffic/current',
                'predicted_traffic': '/api/traffic/predicted',
                'optimize_route': '/api/route/optimize',
                'weather': '/api/weather/current',
                'events': '/api/events',
                'metrics': '/api/metrics'
            }
        }
    
    return app


if __name__ == '__main__':
    app = create_app()
    print("=" * 60)
    print("UrbanFlow AI Traffic Prediction System")
    print("=" * 60)
    print("Server starting on http://localhost:5000")
    print("API Documentation: http://localhost:5000/")
    print("=" * 60)
    # Run with debug=False to avoid the development server warning
    # Set debug=True only when needed for development
    app.run(debug=False, host='0.0.0.0', port=5000)
