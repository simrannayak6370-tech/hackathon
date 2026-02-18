"""
Route Optimization API routes for UrbanFlow AI
Provides endpoints for route planning and optimization.
"""

from flask import Blueprint, jsonify, request
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.data_generator import get_data_generator
from data.database import get_database, serialize_doc
from models.route_optimizer import get_route_optimizer
from models.traffic_model import get_prediction_model

route_bp = Blueprint('route', __name__)


@route_bp.route('/optimize', methods=['POST'])
def optimize_route():
    """
    Optimize route from origin to destination.
    
    Request body:
        {
            "origin": {"lat": float, "lng": float},
            "destination": {"lat": float, "lng": float},
            "optimization": "fastest" | "shortest" | "eco"
        }
        
    Returns:
        JSON response with optimized route alternatives
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Extract parameters
        origin = data.get('origin')
        destination = data.get('destination')
        optimization = data.get('optimization', 'fastest')
        
        # Validate required fields
        if not origin or not destination:
            return jsonify({
                'success': False,
                'error': 'Origin and destination are required'
            }), 400
        
        if 'lat' not in origin or 'lng' not in origin:
            return jsonify({
                'success': False,
                'error': 'Origin must have lat and lng'
            }), 400
            
        if 'lat' not in destination or 'lng' not in destination:
            return jsonify({
                'success': False,
                'error': 'Destination must have lat and lng'
            }), 400
        
        # Validate optimization type
        valid_optimizations = ['fastest', 'shortest', 'eco']
        if optimization not in valid_optimizations:
            optimization = 'fastest'
        
        # Get current traffic data
        generator = get_data_generator()
        current_traffic = generator.generate_current_traffic()
        
        # Update route optimizer with traffic data
        optimizer = get_route_optimizer()
        optimizer.update_traffic(current_traffic)
        
        # Find routes
        origin_coord = (origin['lat'], origin['lng'])
        dest_coord = (destination['lat'], destination['lng'])
        
        routes = optimizer.find_route(origin_coord, dest_coord, optimization)
        
        if not routes:
            return jsonify({
                'success': False,
                'error': 'Could not find a route between the specified locations'
            }), 404
        
        # Get predictions for each route
        model = get_prediction_model()
        
        for route in routes:
            route_road_ids = []
            for segment in route.get('segments', []):
                if segment.get('from'):
                    route_road_ids.append(f"N{int(segment['from'].get('id', 'N000')[1:]):03d}")
            
            # Add predictions to route
            route['predictions'] = model.predict_single_route(
                [{'road_id': rid} for rid in route_road_ids[:5]], 
                current_traffic
            )
        
        # Store route in history
        db = get_database()
        route_history = {
            'origin': origin,
            'destination': destination,
            'optimization': optimization,
            'routes_count': len(routes),
            'selected_route': routes[0]['route_id'] if routes else None
        }
        db.insert_route_history(route_history)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'origin': origin,
            'destination': destination,
            'optimization': optimization,
            'routes': routes,
            'count': len(routes)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@route_bp.route('/alternatives', methods=['POST'])
def get_route_alternatives():
    """
    Get alternative routes for a given origin and destination.
    
    Request body:
        {
            "origin": {"lat": float, "lng": float},
            "destination": {"lat": float, "lng": float}
        }
        
    Returns:
        JSON response with route alternatives using different optimization strategies
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        origin = data.get('origin')
        destination = data.get('destination')
        
        if not origin or not destination:
            return jsonify({
                'success': False,
                'error': 'Origin and destination are required'
            }), 400
        
        # Get traffic data
        generator = get_data_generator()
        current_traffic = generator.generate_current_traffic()
        
        # Update optimizer
        optimizer = get_route_optimizer()
        optimizer.update_traffic(current_traffic)
        
        origin_coord = (origin['lat'], origin['lng'])
        dest_coord = (destination['lat'], destination['lng'])
        
        # Get routes with different optimizations
        all_routes = []
        for opt in ['fastest', 'shortest', 'eco']:
            routes = optimizer.find_route(origin_coord, dest_coord, opt)
            all_routes.extend(routes)
        
        if not all_routes:
            return jsonify({
                'success': False,
                'error': 'Could not find routes'
            }), 404
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'origin': origin,
            'destination': destination,
            'routes': all_routes,
            'count': len(all_routes)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@route_bp.route('/history', methods=['GET'])
def get_route_history():
    """
    Get route optimization history.
    
    Query params:
        limit: Number of recent routes to return (default: 10)
        
    Returns:
        JSON response with route history
    """
    try:
        limit = request.args.get('limit', 10, type=int)
        
        db = get_database()
        history = db.get_route_history(limit=limit)
        history = serialize_doc(history)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': history,
            'count': len(history)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@route_bp.route('/compare', methods=['POST'])
def compare_routes():
    """
    Compare multiple route options.
    
    Request body:
        {
            "origin": {"lat": float, "lng": float},
            "destination": {"lat": float, "lng": float},
            "routes": [
                {"id": "route_1", "name": "Route 1"},
                ...
            ]
        }
        
    Returns:
        JSON response with comparison data
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        origin = data.get('origin')
        destination = data.get('destination')
        
        if not origin or not destination:
            return jsonify({
                'success': False,
                'error': 'Origin and destination are required'
            }), 400
        
        # Get traffic data
        generator = get_data_generator()
        current_traffic = generator.generate_current_traffic()
        
        # Update optimizer
        optimizer = get_route_optimizer()
        optimizer.update_traffic(current_traffic)
        
        origin_coord = (origin['lat'], origin['lng'])
        dest_coord = (destination['lat'], destination['lng'])
        
        # Get all route types
        routes = optimizer.find_route(origin_coord, dest_coord, 'fastest')
        
        # Calculate CO2 estimates (simplified)
        for route in routes:
            distance_km = route['distance']
            # Assume average vehicle emits 120g CO2/km
            route['co2_estimate_kg'] = round(distance_km * 0.12, 2)
            route['fuel_estimate_l'] = round(distance_km * 0.08, 2)  # ~8L/100km
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'origin': origin,
            'destination': destination,
            'routes': routes,
            'comparison': {
                'fastest': routes[0] if len(routes) > 0 else None,
                'shortest': next((r for r in routes if r['optimization'] == 'shortest'), routes[0] if routes else None),
                'eco': next((r for r in routes if r['optimization'] == 'eco'), routes[0] if routes else None)
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
