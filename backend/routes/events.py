"""
Events API routes for UrbanFlow AI
Provides endpoints for event data and traffic impact analysis.
"""

from flask import Blueprint, jsonify, request
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.data_generator import get_data_generator
from data.database import get_database, serialize_doc
from models.traffic_model import get_prediction_model

events_bp = Blueprint('events', __name__)


@events_bp.route('', methods=['GET'])
def get_events():
    """
    Get upcoming events that may affect traffic.
    
    Query params:
        date: Optional specific date (YYYY-MM-DD)
        type: Optional event type filter (concert, festival, celebration, sports)
        
    Returns:
        JSON response with event data and traffic impact
    """
    try:
        # Get query parameters
        date_filter = request.args.get('date')
        event_type = request.args.get('type')
        
        # Get events from data generator
        generator = get_data_generator()
        events = generator.get_events()
        
        # Filter by date if specified
        if date_filter:
            events = [e for e in events if e['date'] == date_filter]
        
        # Filter by type if specified
        if event_type:
            events = [e for e in events if e['type'] == event_type]
        
        # Add traffic impact for each event
        for event in events:
            event['traffic_impact'] = _calculate_event_impact(event)
            event['recommended_routes'] = _get_recommended_routes(event)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'city': 'New York',
            'data': events,
            'count': len(events)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@events_bp.route('/<event_id>', methods=['GET'])
def get_event(event_id):
    """
    Get details for a specific event.
    
    Args:
        event_id: Event identifier
        
    Returns:
        JSON response with event details and traffic impact analysis
    """
    try:
        # Get events from data generator
        generator = get_data_generator()
        events = generator.get_events()
        
        # Find the specific event
        event = None
        for e in events:
            if e['id'] == event_id:
                event = e
                break
        
        if not event:
            return jsonify({
                'success': False,
                'error': f'Event {event_id} not found'
            }), 404
        
        # Add traffic impact analysis
        event['traffic_impact'] = _calculate_event_impact(event)
        event['recommended_routes'] = _get_recommended_routes(event)
        event['affected_roads'] = _get_affected_roads(event)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': event
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@events_bp.route('/impact', methods=['GET'])
def get_events_impact():
    """
    Get overall events impact on traffic.
    
    Returns:
        JSON response with events impact summary
    """
    try:
        # Get events from data generator
        generator = get_data_generator()
        events = generator.get_events()
        
        # Calculate overall impact
        total_events = len(events)
        high_impact_events = 0
        medium_impact_events = 0
        low_impact_events = 0
        
        for event in events:
            attendance = event.get('expected_attendance', 0)
            if attendance > 50000:
                high_impact_events += 1
            elif attendance > 15000:
                medium_impact_events += 1
            else:
                low_impact_events += 1
        
        # Get current traffic data
        current_traffic = generator.generate_current_traffic()
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_events': total_events,
                'high_impact': high_impact_events,
                'medium_impact': medium_impact_events,
                'low_impact': low_impact_events,
                'current_traffic_roads': len(current_traffic)
            },
            'recommendations': _get_overall_recommendations(events)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def _calculate_event_impact(event):
    """Calculate traffic impact based on event characteristics."""
    attendance = event.get('expected_attendance', 0)
    impact_radius = event.get('impact_radius', 1.0)
    event_type = event.get('type', 'concert')
    
    # Base impact factor from attendance
    if attendance > 50000:
        impact_level = 'high'
        impact_factor = 0.4
    elif attendance > 15000:
        impact_level = 'medium'
        impact_factor = 0.6
    else:
        impact_level = 'low'
        impact_factor = 0.8
    
    # Type-specific adjustments
    type_factors = {
        'concert': 0.85,
        'festival': 0.70,
        'celebration': 0.60,
        'sports': 0.75,
        'conference': 0.90
    }
    
    type_factor = type_factors.get(event_type, 0.8)
    
    return {
        'level': impact_level,
        'factor': round(impact_factor * type_factor, 2),
        'expected_delay_minutes': int((1 - impact_factor * type_factor) * 60),
        'affected_radius_km': impact_radius,
        'description': _get_impact_description(impact_level)
    }


def _get_impact_description(level):
    """Get description of impact level."""
    descriptions = {
        'high': 'Major traffic disruptions expected. Consider alternative routes or public transportation.',
        'moderate': 'Moderate traffic delays expected in surrounding area.',
        'low': 'Minor traffic impact expected. Some congestion near venue.'
    }
    return descriptions.get(level, 'Traffic impact uncertain.')


def _get_recommended_routes(event):
    """Get recommended routes to avoid event area."""
    location = event.get('location', {})
    
    # Generate recommendations based on event location
    recommendations = [
        {
            'type': 'avoid',
            'description': 'Avoid direct routes through event venue area',
            'alternative': 'Use peripheral roads to bypass the area'
        },
        {
            'type': 'public_transit',
            'description': 'Consider using public transportation',
            'alternative': 'Subway or bus recommended over driving'
        },
        {
            'type': 'timing',
            'description': 'If driving is necessary',
            'alternative': 'Arrive or depart 30 minutes before/after event'
        }
    ]
    
    return recommendations


def _get_affected_roads(event):
    """Get list of roads likely affected by the event."""
    # This is a simplified version - in a real system, 
    # this would use geocoding and road network data
    location = event.get('location', {})
    impact_radius = event.get('impact_radius', 1.0)
    
    # Generate dummy affected roads based on location
    generator = get_data_generator()
    current_traffic = generator.generate_current_traffic()
    
    # Return first few roads as "affected" (simplified)
    return [
        {
            'road_id': road['road_id'],
            'road_name': road['road_name'],
            'distance_km': round(impact_radius * 0.5, 1)
        }
        for road in current_traffic[:5]
    ]


def _get_overall_recommendations(events):
    """Get overall recommendations based on all events."""
    recommendations = []
    
    high_attendance_events = [e for e in events if e.get('expected_attendance', 0) > 50000]
    
    if high_attendance_events:
        recommendations.append({
            'priority': 'high',
            'message': f'{len(high_attendance_events)} major event(s) expected. Plan ahead and consider alternative routes.'
        })
    
    recommendations.append({
        'priority': 'info',
        'message': 'Check real-time traffic before departing for event venues.'
    })
    
    recommendations.append({
        'priority': 'info',
        'message': 'Public transportation is recommended for events with high attendance.'
    })
    
    return recommendations
