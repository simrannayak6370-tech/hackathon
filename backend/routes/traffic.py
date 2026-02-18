"""
Traffic API routes for UrbanFlow AI
Provides endpoints for traffic data and predictions.
"""

from flask import Blueprint, jsonify, request
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.data_generator import get_data_generator, TrafficDataGenerator
from data.database import get_database, serialize_doc
from models.traffic_model import get_prediction_model

traffic_bp = Blueprint('traffic', __name__)


@traffic_bp.route('/cities', methods=['GET'])
def get_cities():
    """
    Get list of available cities.
    
    Returns:
        JSON response with list of cities and their coordinates
    """
    try:
        cities = TrafficDataGenerator.get_available_cities()
        
        # Get city coordinates from config
        from config import Config
        config = Config()
        city_data = []
        for city in cities:
            coords = config.CITY_COORDINATES.get(city, {})
            city_data.append({
                'name': city,
                'lat': coords.get('lat'),
                'lng': coords.get('lng'),
                'zoom': coords.get('zoom')
            })
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': city_data,
            'count': len(city_data)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@traffic_bp.route('/current', methods=['GET'])
def get_current_traffic():
    """
    Get current traffic conditions.
    
    Query params:
        city: City name (default: New York)
        
    Returns:
        JSON response with current traffic data for all roads
    """
    try:
        city = request.args.get('city', 'New York')
        generator = get_data_generator(city=city)
        traffic_data = generator.generate_current_traffic()
        
        # Store in database
        db = get_database()
        db.insert_traffic_data(traffic_data)
        traffic_data = serialize_doc(traffic_data)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'city': generator.get_city(),
            'coordinates': generator.get_city_coordinates(),
            'data': traffic_data,
            'count': len(traffic_data)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@traffic_bp.route('/predicted', methods=['GET'])
def get_predicted_traffic():
    """
    Get predicted traffic congestion for the next 1-3 hours.
    
    Query params:
        hours: Number of hours to predict (1-3, default: 3)
        road_id: Optional specific road ID
        
    Returns:
        JSON response with predicted traffic data
    """
    try:
        hours = request.args.get('hours', 3, type=int)
        road_id = request.args.get('road_id')
        
        # Clamp hours to valid range
        hours = max(1, min(3, hours))
        
        # Get current traffic data
        generator = get_data_generator()
        current_traffic = generator.generate_current_traffic()
        
        # Filter by road_id if specified
        if road_id:
            current_traffic = [t for t in current_traffic if t['road_id'] == road_id]
        
        # Get predictions
        model = get_prediction_model()
        predictions = model.predict(current_traffic, hours_ahead=hours)
        
        # Store predictions in database
        db = get_database()
        all_predictions = []
        for pred in predictions:
            all_predictions.extend(pred['predictions'])
        db.insert_predictions(all_predictions)
        predictions = serialize_doc(predictions)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'prediction_horizon': hours,
            'data': predictions,
            'count': len(predictions)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@traffic_bp.route('/history', methods=['GET'])
def get_traffic_history():
    """
    Get historical traffic data.
    
    Query params:
        hours: Number of hours of history (default: 24)
        road_id: Optional specific road ID
        
    Returns:
        JSON response with historical traffic data
    """
    try:
        hours = request.args.get('hours', 24, type=int)
        road_id = request.args.get('road_id')
        
        # Get historical data from database
        db = get_database()
        history = db.get_traffic_history(road_id=road_id, hours=hours)
        
        # Serialize the data to handle MongoDB ObjectId
        history = serialize_doc(history)
        
        # If no data in DB, generate synthetic history
        if not history:
            generator = get_data_generator()
            history_data = generator.generate_historical_data(days=hours//24 + 1)
            
            if road_id:
                history_data = history_data[history_data['road_id'] == road_id]
            
            # Convert to list of dicts
            history = history_data.to_dict('records')
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'hours': hours,
            'road_id': road_id,
            'data': history[-hours*10:] if len(history) > hours*10 else history,  # Limit records
            'count': len(history)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@traffic_bp.route('/road/<road_id>', methods=['GET'])
def get_road_traffic(road_id):
    """
    Get current traffic for a specific road.
    
    Args:
        road_id: Road identifier
        
    Returns:
        JSON response with road traffic data
    """
    try:
        generator = get_data_generator()
        all_traffic = generator.generate_current_traffic()
        
        # Find the specific road
        road_data = None
        for traffic in all_traffic:
            if traffic['road_id'] == road_id:
                road_data = traffic
                break
        
        if not road_data:
            return jsonify({
                'success': False,
                'error': f'Road {road_id} not found'
            }), 404
        
        # Get predictions for this road
        model = get_prediction_model()
        predictions = model.predict([road_data], hours_ahead=3)
        
        road_data = serialize_doc(road_data)
        predictions_data = serialize_doc(predictions[0]['predictions']) if predictions else []
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'road': road_data,
            'predictions': predictions_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@traffic_bp.route('/heatmap', methods=['GET'])
def get_traffic_heatmap():
    """
    Get traffic data formatted for heatmap visualization.
    
    Returns:
        JSON response with heatmap data
    """
    try:
        generator = get_data_generator()
        traffic_data = generator.generate_current_traffic()
        
        # Format for heatmap
        heatmap_data = []
        for road in traffic_data:
            if road.get('coordinates'):
                coords = road['coordinates']
                heatmap_data.append({
                    'road_id': road['road_id'],
                    'road_name': road['road_name'],
                    'congestion': road['congestion'],
                    'congestion_level': road['congestion_level'],
                    'coordinates': coords,
                    'lat': (coords[0][0] + coords[1][0]) / 2,
                    'lng': (coords[0][1] + coords[1][1]) / 2
                })
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': heatmap_data,
            'count': len(heatmap_data)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@traffic_bp.route('/metrics', methods=['GET'])
def get_traffic_metrics():
    """
    Get dashboard metrics.
    
    Returns:
        JSON response with traffic metrics
    """
    try:
        generator = get_data_generator()
        traffic_data = generator.generate_current_traffic()
        
        # Calculate metrics
        total_roads = len(traffic_data)
        avg_congestion = sum(t['congestion'] for t in traffic_data) / total_roads
        avg_speed = sum(t['current_speed'] for t in traffic_data) / total_roads
        
        # Count by congestion level
        congestion_counts = {
            'low': 0,
            'moderate': 0,
            'high': 0,
            'severe': 0
        }
        for t in traffic_data:
            level = t.get('congestion_level', 'moderate')
            congestion_counts[level] = congestion_counts.get(level, 0) + 1
        
        # Get current weather impact
        weather = generator.generate_weather()
        
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'avg_congestion': round(avg_congestion, 1),
            'congestion_index': round(avg_congestion),  # 0-100 scale
            'avg_speed': round(avg_speed, 1),
            'total_roads': total_roads,
            'congestion_levels': congestion_counts,
            'weather': {
                'condition': weather['condition'],
                'temperature': weather['temperature'],
                'traffic_impact': weather['traffic_impact']
            },
            'status': _get_traffic_status(avg_congestion)
        }
        
        # Store in database
        db = get_database()
        db.insert_metrics(metrics)
        metrics = serialize_doc(metrics)
        
        return jsonify({
            'success': True,
            'data': metrics
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def _get_traffic_status(avg_congestion):
    """Get traffic status based on average congestion."""
    if avg_congestion < 25:
        return "free"
    elif avg_congestion < 50:
        return "moderate"
    elif avg_congestion < 75:
        return "congested"
    else:
        return "severe"
