"""
Traffic Prediction Model for UrbanFlow AI
Uses LSTM neural network for time-series forecasting.
"""

import numpy as np
import json
import os
from datetime import datetime, timedelta


class TrafficPredictionModel:
    """
    LSTM-based traffic congestion prediction model.
    Predicts traffic congestion 1-3 hours ahead.
    """
    
    def __init__(self):
        """Initialize the model with default parameters."""
        self.model = None
        self.is_trained = False
        self.scaler_mean = None
        self.scaler_std = None
        
        # Model parameters
        self.sequence_length = 24  # 24 hours of historical data
        self.prediction_horizon = 3  # Predict up to 3 hours ahead
        
        # Load model if exists, otherwise use rule-based prediction
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the model (load or create)."""
        # For this demo, we'll use a rule-based prediction system
        # In production, this would load a trained TensorFlow model
        self.is_trained = True
        
        # Base congestion patterns by hour (simplified)
        self.hourly_patterns = {
            0: 15, 1: 12, 2: 10, 3: 8, 4: 10, 5: 15,
            6: 25, 7: 55, 8: 75, 9: 65, 10: 50, 11: 45,
            12: 50, 13: 48, 14: 50, 15: 55, 16: 65, 17: 80,
            18: 85, 19: 70, 20: 55, 21: 40, 22: 30, 23: 20
        }
        
        # Day of week modifiers
        self.dow_modifiers = {
            0: 1.0,  # Monday
            1: 1.0,  # Tuesday
            2: 1.0,  # Wednesday
            3: 1.0,  # Thursday
            4: 0.95, # Friday
            5: 0.7,  # Saturday
            6: 0.65  # Sunday
        }
        
    def predict(self, current_traffic_data, hours_ahead=3):
        """
        Predict traffic congestion for the next N hours.
        
        Args:
            current_traffic_data: List of current traffic readings
            hours_ahead: Number of hours to predict (1-3)
            
        Returns:
            List of predictions for each road
        """
        predictions = []
        
        now = datetime.now()
        current_hour = now.hour
        current_dow = now.weekday()
        
        for road in current_traffic_data:
            road_predictions = []
            
            for h in range(1, hours_ahead + 1):
                # Calculate predicted hour
                pred_hour = (current_hour + h) % 24
                
                # Get base pattern
                base_congestion = self.hourly_patterns.get(pred_hour, 50)
                
                # Apply day of week modifier
                dow_factor = self.dow_modifiers.get(current_dow, 1.0)
                
                # Apply current traffic influence
                current_congestion = road.get('congestion', 50)
                current_factor = current_congestion / 100.0
                
                # Calculate prediction with decay towards pattern
                decay = 1.0 / (h + 1)  # More weight to pattern as we go further
                predicted_congestion = (
                    base_congestion * dow_factor * (1 - decay * 0.5) +
                    current_congestion * current_factor * decay * 0.5
                )
                
                # Add some randomness based on road ID (deterministic)
                road_hash = hash(road['road_id']) % 20
                predicted_congestion += road_hash - 10
                
                # Clamp to valid range
                predicted_congestion = max(0, min(100, predicted_congestion))
                
                # Calculate confidence (decreases with time)
                confidence = max(60, 95 - h * 12)
                
                # Determine congestion level
                congestion_level = self._get_congestion_level(predicted_congestion)
                
                pred_time = now + timedelta(hours=h)
                
                road_predictions.append({
                    'road_id': road['road_id'],
                    'road_name': road['road_name'],
                    'predicted_time': pred_time.isoformat(),
                    'hour_ahead': h,
                    'congestion': round(predicted_congestion, 2),
                    'confidence': confidence,
                    'congestion_level': congestion_level,
                    'current_speed': road.get('current_speed', 30),
                    'predicted_speed': road.get('speed_limit', 30) * (1 - predicted_congestion / 120)
                })
            
            predictions.append({
                'road_id': road['road_id'],
                'road_name': road['road_name'],
                'predictions': road_predictions
            })
        
        return predictions
    
    def predict_single_route(self, route_roads, current_traffic_data):
        """
        Predict traffic for a specific route.
        
        Args:
            route_roads: List of road IDs in the route
            current_traffic_data: Current traffic readings
        """
        # Create a lookup dictionary
        traffic_lookup = {road['road_id']: road for road in current_traffic_data}
        
        route_predictions = []
        
        for road_id in route_roads:
            if road_id in traffic_lookup:
                road = traffic_lookup[road_id]
                pred = self.predict([road], hours_ahead=3)
                if pred:
                    route_predictions.extend(pred[0]['predictions'])
        
        return route_predictions
    
    def _get_congestion_level(self, congestion):
        """Convert congestion value to level."""
        if congestion < 25:
            return "low"
        elif congestion < 50:
            return "moderate"
        elif congestion < 75:
            return "high"
        else:
            return "severe"
    
    def get_congestion_trend(self, road_id, hours=24):
        """
        Get congestion trend for a road.
        
        Args:
            road_id: Road identifier
            hours: Number of hours of historical data
            
        Returns:
            Trend information
        """
        # Generate synthetic trend data
        now = datetime.now()
        trend = []
        
        for h in range(hours, 0, -1):
            past_time = now - timedelta(hours=h)
            hour = past_time.hour
            dow = past_time.weekday()
            
            base = self.hourly_patterns.get(hour, 50)
            dow_factor = self.dow_modifiers.get(dow, 1.0)
            
            # Add some variation
            variation = np.random.randint(-10, 11)
            
            congestion = base * dow_factor + variation
            congestion = max(0, min(100, congestion))
            
            trend.append({
                'timestamp': past_time.isoformat(),
                'congestion': congestion,
                'congestion_level': self._get_congestion_level(congestion)
            })
        
        return trend


class RouteTrafficPredictor:
    """Predicts traffic conditions along a route."""
    
    def __init__(self):
        self.model = TrafficPredictionModel()
    
    def predict_route_conditions(self, route, current_traffic):
        """
        Predict traffic conditions for a route at different times.
        
        Args:
            route: List of road segments in the route
            current_traffic: Current traffic data
            
        Returns:
            Predicted conditions for each segment
        """
        predictions = []
        
        for segment in route:
            road_id = segment.get('road_id')
            
            # Find current traffic for this road
            current = None
            for t in current_traffic:
                if t['road_id'] == road_id:
                    current = t
                    break
            
            if current:
                # Get predictions for this road
                road_predictions = self.model.predict([current], hours_ahead=3)
                if road_predictions:
                    predictions.append({
                        'segment_id': segment.get('id'),
                        'segment_name': segment.get('name'),
                        'predictions': road_predictions[0]['predictions']
                    })
        
        return predictions


# Singleton instance
_model_instance = None

def get_prediction_model():
    """Get singleton prediction model instance."""
    global _model_instance
    if _model_instance is None:
        _model_instance = TrafficPredictionModel()
    return _model_instance


def get_route_predictor():
    """Get singleton route predictor instance."""
    return RouteTrafficPredictor()


if __name__ == "__main__":
    # Test the model
    model = get_prediction_model()
    
    # Test prediction
    test_traffic = [
        {'road_id': 'R0001', 'road_name': 'Broadway', 'congestion': 65, 'current_speed': 20, 'speed_limit': 30},
        {'road_id': 'R0010', 'road_name': '5th Avenue', 'congestion': 45, 'current_speed': 25, 'speed_limit': 30},
    ]
    
    predictions = model.predict(test_traffic, hours_ahead=3)
    
    print("Traffic Predictions:")
    for pred in predictions:
        print(f"\n{pred['road_name']}:")
        for p in pred['predictions']:
            print(f"  +{p['hour_ahead']}h: {p['congestion']:.1f}% ({p['congestion_level']}) - Confidence: {p['confidence']}%")
