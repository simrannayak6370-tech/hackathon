"""
Weather API routes for UrbanFlow AI
Provides endpoints for weather data and forecasts.
"""

from flask import Blueprint, jsonify, request
from datetime import datetime, timedelta
import sys
import os
import random

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.data_generator import get_data_generator, WeatherSimulator
from data.database import get_database, serialize_doc

weather_bp = Blueprint('weather', __name__)


@weather_bp.route('/current', methods=['GET'])
def get_current_weather():
    """
    Get current weather conditions.
    
    Returns:
        JSON response with current weather data
    """
    try:
        generator = get_data_generator()
        weather = generator.generate_weather()
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': weather
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@weather_bp.route('/forecast', methods=['GET'])
def get_weather_forecast():
    """
    Get weather forecast.
    
    Query params:
        hours: Number of hours to forecast (default: 24)
        
    Returns:
        JSON response with weather forecast
    """
    try:
        hours = request.args.get('hours', 24, type=int)
        hours = max(1, min(72, hours))  # Max 72 hours
        
        simulator = WeatherSimulator()
        forecast = simulator.get_forecast(hours=hours)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'forecast_hours': hours,
            'data': forecast
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@weather_bp.route('/impact', methods=['GET'])
def get_weather_impact():
    """
    Get weather impact on traffic.
    
    Returns:
        JSON response with weather impact analysis
    """
    try:
        generator = get_data_generator()
        weather = generator.generate_weather()
        
        # Calculate traffic impact based on weather
        impact = _calculate_weather_impact(weather)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'weather': {
                'condition': weather['condition'],
                'temperature': weather['temperature'],
                'description': weather['description']
            },
            'impact': impact
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@weather_bp.route('/alerts', methods=['GET'])
def get_weather_alerts():
    """
    Get weather alerts that may affect traffic.
    
    Returns:
        JSON response with weather alerts
    """
    try:
        generator = get_data_generator()
        weather = generator.generate_weather()
        
        alerts = []
        
        # Check for severe weather conditions
        if weather['condition'] in ['Rain', 'Snow', 'Storm']:
            alerts.append({
                'type': 'weather',
                'severity': 'moderate',
                'title': f"{weather['condition']} Warning",
                'description': f"Current {weather['condition'].lower()} conditions may affect traffic flow.",
                'recommendation': "Allow extra travel time and drive carefully."
            })
        
        if weather['condition'] == 'Snow':
            alerts.append({
                'type': 'weather',
                'severity': 'high',
                'title': 'Winter Weather Advisory',
                'description': 'Snow expected. Roads may be slippery.',
                'recommendation': 'Consider using public transportation.'
            })
        
        if weather['temperature'] < 0:
            alerts.append({
                'type': 'temperature',
                'severity': 'moderate',
                'title': 'Freezing Conditions',
                'description': f"Temperature {weather['temperature']}°C. Possible ice on roads.",
                'recommendation': 'Drive with caution.'
            })
        
        if weather['wind_speed'] > 40:
            alerts.append({
                'type': 'wind',
                'severity': 'high',
                'title': 'High Wind Warning',
                'description': f"Wind speeds up to {weather['wind_speed']} km/h.",
                'recommendation': 'Avoid high-profile vehicles.'
            })
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'alerts': alerts,
            'count': len(alerts)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def _calculate_weather_impact(weather):
    """Calculate the impact of weather on traffic."""
    condition = weather.get('condition', 'Clear')
    temperature = weather.get('temperature', 20)
    wind_speed = weather.get('wind_speed', 10)
    
    # Base impact factor
    impact_factor = weather.get('traffic_impact', 1.0)
    
    # Additional impacts
    impacts = []
    
    if condition in ['Rain', 'Drizzle']:
        impacts.append({
            'factor': 0.85,
            'description': 'Wet roads reduce traction and speed'
        })
    
    if condition == 'Snow':
        impacts.append({
            'factor': 0.50,
            'description': 'Snow significantly reduces road capacity'
        })
    
    if condition == 'Fog':
        impacts.append({
            'factor': 0.70,
            'description': 'Reduced visibility requires slower speeds'
        })
    
    if temperature < 0:
        impacts.append({
            'factor': 0.80,
            'description': 'Ice and frost create hazardous conditions'
        })
    
    if temperature > 35:
        impacts.append({
            'factor': 0.90,
            'description': 'Extreme heat may affect vehicle performance'
        })
    
    if wind_speed > 30:
        impacts.append({
            'factor': 0.85,
            'description': 'High winds affect high-profile vehicles'
        })
    
    # Calculate overall impact
    overall_impact = impact_factor
    for imp in impacts:
        overall_impact *= imp['factor']
    
    return {
        'overall_impact': round(overall_impact, 2),
        'description': _get_impact_description(overall_impact),
        'factors': impacts,
        'recommendations': _get_recommendations(impacts)
    }


def _get_impact_description(impact):
    """Get description of overall impact."""
    if impact >= 0.9:
        return "Minimal impact on traffic"
    elif impact >= 0.7:
        return "Moderate impact expected"
    elif impact >= 0.5:
        return "Significant impact on traffic"
    else:
        return "Severe weather conditions - expect major delays"


def _get_recommendations(impacts):
    """Get recommendations based on weather impacts."""
    recommendations = []
    
    if any('Snow' in str(imp) for imp in impacts):
        recommendations.append("Use winter tires or chains")
        recommendations.append("Allow extra travel time")
    
    if any('Rain' in str(imp) for imp in impacts):
        recommendations.append("Reduce speed in wet conditions")
        recommendations.append("Increase following distance")
    
    if any('Fog' in str(imp) for imp in impacts):
        recommendations.append("Use low beam headlights")
        recommendations.append("Reduce speed significantly")
    
    if not recommendations:
        recommendations.append("Normal driving conditions")
    
    return recommendations
