"""
Data Generator for UrbanFlow AI Traffic Prediction System

This module generates realistic simulated traffic data including:
- Historical traffic patterns
- Weather conditions
- Events
- Real-time traffic flow
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
import json
import os


class TrafficDataGenerator:
    """Generates realistic simulated traffic data."""
    
    def __init__(self, seed=42):
        """Initialize the data generator with a seed for reproducibility."""
        np.random.seed(seed)
        random.seed(seed)
        self.seed = seed
        
        # Define major roads in New York (simplified grid)
        self.roads = self._generate_road_network()
        
        # Define major intersections
        self.intersections = self._generate_intersections()
        
        # Events data
        self.events = self._generate_events()
        
    def _generate_road_network(self):
        """Generate a simplified road network for New York."""
        roads = []
        
        # Horizontal roads (East-West)
        major_horizontal = [
            {"name": "Broadway", "lanes": 4, "speed_limit": 30},
            {"name": "14th Street", "lanes": 3, "speed_limit": 25},
            {"name": "23rd Street", "lanes": 3, "speed_limit": 25},
            {"name": "34th Street", "lanes": 4, "speed_limit": 30},
            {"name": "42nd Street", "lanes": 4, "speed_limit": 25},
            {"name": "57th Street", "lanes": 3, "speed_limit": 30},
            {"name": "79th Street", "lanes": 2, "speed_limit": 25},
            {"name": "96th Street", "lanes": 2, "speed_limit": 25},
        ]
        
        # Vertical roads (North-South)
        major_vertical = [
            {"name": "Broadway", "lanes": 4, "speed_limit": 25},
            {"name": "5th Avenue", "lanes": 3, "speed_limit": 30},
            {"name": "6th Avenue", "lanes": 3, "speed_limit": 30},
            {"name": "7th Avenue", "lanes": 3, "speed_limit": 25},
            {"name": "8th Avenue", "lanes": 3, "speed_limit": 30},
            {"name": "Park Avenue", "lanes": 4, "speed_limit": 30},
            {"name": "Lexington Avenue", "lanes": 3, "speed_limit": 25},
            {"name": "Amsterdam Avenue", "lanes": 2, "speed_limit": 25},
            {"name": "West End Avenue", "lanes": 2, "speed_limit": 30},
        ]
        
        # Generate road segments
        road_id = 0
        
        for h in major_horizontal:
            for i in range(5):  # 5 segments per road
                roads.append({
                    "id": f"R{road_id:04d}",
                    "name": h["name"],
                    "type": "horizontal",
                    "lanes": h["lanes"],
                    "speed_limit": h["speed_limit"],
                    "congestion": 50,  # base congestion
                    "coordinates": self._get_road_coordinates(h["name"], "horizontal", i)
                })
                road_id += 1
                
        for v in major_vertical:
            for i in range(5):  # 5 segments per road
                roads.append({
                    "id": f"R{road_id:04d}",
                    "name": v["name"],
                    "type": "vertical",
                    "lanes": v["lanes"],
                    "speed_limit": v["speed_limit"],
                    "congestion": 50,
                    "coordinates": self._get_road_coordinates(v["name"], "vertical", i)
                })
                road_id += 1
                
        return roads
    
    def _get_road_coordinates(self, road_name, road_type, segment):
        """Get coordinates for a road segment."""
        # Simplified Manhattan grid coordinates
        base_coords = {
            "horizontal": {
                "14th Street": [(40.7378, -74.0007), (40.7378, -73.9967)],
                "23rd Street": [(40.7423, -74.0007), (40.7423, -73.9967)],
                "34th Street": [(40.7503, -74.0007), (40.7503, -73.9967)],
                "42nd Street": [(40.7563, -74.0007), (40.7563, -73.9967)],
                "57th Street": [(40.7643, -74.0007), (40.7643, -73.9967)],
            },
            "vertical": {
                "5th Avenue": [(40.7527, -73.9772), (40.7127, -73.9772)],
                "6th Avenue": [(40.7527, -73.9850), (40.7127, -73.9850)],
                "7th Avenue": [(40.7527, -73.9928), (40.7127, -73.9928)],
                "Park Avenue": [(40.7527, -73.9778), (40.7127, -73.9778)],
            }
        }
        
        # Return approximate coordinates
        if road_type == "horizontal":
            lat = 40.75 - (segment * 0.015)
            return [(lat, -74.01), (lat, -73.99)]
        else:
            lng = -73.99 + (segment * 0.005)
            return [(40.77, lng), (40.71, lng)]
    
    def _generate_intersections(self):
        """Generate major intersections."""
        intersections = []
        
        # Major intersections in Manhattan
        major_streets = [
            "14th Street", "23rd Street", "34th Street", "42nd Street", "57th Street"
        ]
        major_avenues = [
            "5th Avenue", "6th Avenue", "7th Avenue", "Broadway", "Park Avenue"
        ]
        
        idx = 0
        for street in major_streets:
            for avenue in major_avenues:
                intersections.append({
                    "id": f"I{idx:03d}",
                    "name": f"{street} & {avenue}",
                    "lat": 40.75 - (major_streets.index(street) * 0.015),
                    "lng": -73.98 + (major_avenues.index(avenue) * 0.008),
                    "congestion": 50
                })
                idx += 1
                
        return intersections
    
    def _generate_events(self):
        """Generate simulated events that affect traffic."""
        events = [
            {
                "id": "E001",
                "name": "Madison Square Garden Event",
                "type": "concert",
                "location": {"lat": 40.7505, "lng": -73.9934},
                "date": datetime.now().strftime("%Y-%m-%d"),
                "time": "19:00",
                "expected_attendance": 20000,
                "impact_radius": 1.0  # km
            },
            {
                "id": "E002",
                "name": "Central Park Festival",
                "type": "festival",
                "location": {"lat": 40.7829, "lng": -73.9654},
                "date": datetime.now().strftime("%Y-%m-%d"),
                "time": "12:00",
                "expected_attendance": 50000,
                "impact_radius": 2.0
            },
            {
                "id": "E003",
                "name": "Times Square New Year Eve",
                "type": "celebration",
                "location": {"lat": 40.7580, "lng": -73.9855},
                "date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
                "time": "23:00",
                "expected_attendance": 100000,
                "impact_radius": 1.5
            }
        ]
        return events
    
    def get_congestion_pattern(self, hour, day_of_week, is_holiday=False):
        """
        Calculate base congestion based on time and day.
        
        Returns congestion level 0-100.
        """
        # Base pattern: rush hours have higher congestion
        if hour in [7, 8, 9]:  # Morning rush
            base = 70 + np.random.randint(-10, 20)
        elif hour in [17, 18, 19]:  # Evening rush
            base = 80 + np.random.randint(-10, 20)
        elif hour in [10, 11, 12, 13, 14, 15, 16]:  # Midday
            base = 40 + np.random.randint(-15, 15)
        elif hour in [20, 21, 22]:  # Evening
            base = 30 + np.random.randint(-10, 10)
        else:  # Night
            base = 15 + np.random.randint(-10, 10)
        
        # Weekend reduction
        if day_of_week in [5, 6]:  # Saturday, Sunday
            base *= 0.7
            
        # Holiday effect
        if is_holiday:
            base *= 0.5
            
        return max(0, min(100, base))
    
    def generate_historical_data(self, days=30):
        """Generate historical traffic data."""
        records = []
        
        for day in range(days):
            date = datetime.now() - timedelta(days=days-day)
            is_holiday = self._is_holiday(date)
            
            for hour in range(24):
                for road in self.roads:
                    # Get base congestion
                    congestion = self.get_congestion_pattern(
                        hour, 
                        date.weekday(),
                        is_holiday
                    )
                    
                    # Add some randomness per road
                    road_factor = hash(road['id']) % 20 - 10
                    congestion += road_factor
                    congestion = max(0, min(100, congestion))
                    
                    records.append({
                        'timestamp': date.replace(hour=hour, minute=0),
                        'road_id': road['id'],
                        'road_name': road['name'],
                        'congestion': congestion,
                        'speed': road['speed_limit'] * (1 - congestion/150),
                        'volume': int(1000 * (congestion/50))
                    })
                    
        return pd.DataFrame(records)
    
    def _is_holiday(self, date):
        """Check if date is a holiday (simplified)."""
        # Simplified holiday check
        holidays = [
            (1, 1),   # New Year
            (7, 4),   # Independence Day
            (12, 25), # Christmas
            (11, 11), # Veterans Day
        ]
        return (date.month, date.day) in holidays
    
    def generate_current_traffic(self):
        """Generate current traffic conditions."""
        now = datetime.now()
        hour = now.hour
        day = now.weekday()
        
        traffic_data = []
        
        for road in self.roads:
            # Get base congestion
            congestion = self.get_congestion_pattern(hour, day)
            
            # Add road-specific factor
            road_factor = hash(road['id']) % 20 - 10
            congestion += road_factor
            
            # Add small random variation
            congestion += np.random.randint(-5, 6)
            congestion = max(0, min(100, congestion))
            
            traffic_data.append({
                'road_id': road['id'],
                'road_name': road['name'],
                'type': road['type'],
                'lanes': road['lanes'],
                'speed_limit': road['speed_limit'],
                'current_speed': road['speed_limit'] * (1 - congestion/120),
                'congestion': congestion,
                'congestion_level': self._get_congestion_level(congestion),
                'volume': int(500 + congestion * 10),
                'coordinates': road['coordinates'],
                'last_updated': now.isoformat()
            })
            
        return traffic_data
    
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
    
    def generate_predictions(self, traffic_data, hours=3):
        """Generate traffic predictions for the next N hours."""
        now = datetime.now()
        predictions = []
        
        for hour_ahead in range(1, hours + 1):
            pred_time = now + timedelta(hours=hour_ahead)
            pred_hour = pred_time.hour
            day = pred_time.weekday()
            
            for road in self.roads:
                # Get base congestion
                congestion = self.get_congestion_pattern(pred_hour, day)
                
                # Add prediction uncertainty
                uncertainty = hour_ahead * 5  # More uncertainty for further predictions
                congestion += np.random.randint(-uncertainty, uncertainty)
                
                # Add road-specific factor
                road_factor = hash(road['id']) % 20 - 10
                congestion += road_factor
                
                congestion = max(0, min(100, congestion))
                
                predictions.append({
                    'road_id': road['id'],
                    'road_name': road['name'],
                    'predicted_time': pred_time.isoformat(),
                    'hour_ahead': hour_ahead,
                    'congestion': congestion,
                    'confidence': max(50, 95 - hour_ahead * 15),  # Decreasing confidence
                    'congestion_level': self._get_congestion_level(congestion)
                })
                
        return predictions
    
    def generate_weather(self):
        """Generate current weather conditions (simulated)."""
        # Simulate realistic weather
        conditions = [
            {"main": "Clear", "description": "clear sky", "icon": "01d", "temp_range": (15, 25)},
            {"main": "Clouds", "description": "few clouds", "icon": "02d", "temp_range": (12, 22)},
            {"main": "Rain", "description": "light rain", "icon": "10d", "temp_range": (8, 18)},
        ]
        
        # Weight towards clear weather
        condition = random.choices(conditions, weights=[0.4, 0.35, 0.25])[0]
        
        temp = random.randint(*condition["temp_range"])
        
        return {
            "city": "New York",
            "temperature": temp,
            "feels_like": temp - 2,
            "humidity": random.randint(40, 80),
            "wind_speed": random.randint(5, 20),
            "condition": condition["main"],
            "description": condition["description"],
            "icon": condition["icon"],
            "traffic_impact": self._get_weather_impact(condition["main"]),
            "timestamp": datetime.now().isoformat()
        }
    
    def _get_weather_impact(self, condition):
        """Get traffic impact factor based on weather."""
        impacts = {
            "Clear": 0.95,  # Good conditions
            "Clouds": 0.98,
            "Rain": 0.75,   # Rain reduces speed
            "Snow": 0.50,   # Snow significantly impacts
            "Storm": 0.40
        }
        return impacts.get(condition, 1.0)


class WeatherSimulator:
    """Simulates weather conditions and their impact on traffic."""
    
    def __init__(self):
        self.conditions = [
            "Clear", "Clouds", "Rain", "Snow", "Fog"
        ]
        
    def get_current_weather(self):
        """Get simulated current weather."""
        return TrafficDataGenerator().generate_weather()
    
    def get_forecast(self, hours=24):
        """Get weather forecast."""
        forecast = []
        base = TrafficDataGenerator().generate_weather()
        
        for i in range(hours):
            # Weather changes slowly
            temp_change = random.randint(-2, 2)
            new_temp = base["temperature"] + temp_change
            
            forecast.append({
                "hour": i + 1,
                "temperature": new_temp,
                "condition": base["condition"],
                "traffic_impact": base["traffic_impact"]
            })
            
        return forecast


# Singleton instance
_data_generator = None

def get_data_generator():
    """Get singleton data generator instance."""
    global _data_generator
    if _data_generator is None:
        _data_generator = TrafficDataGenerator()
    return _data_generator


if __name__ == "__main__":
    # Test the data generator
    generator = get_data_generator()
    
    # Generate historical data
    historical = generator.generate_historical_data(7)
    print(f"Generated {len(historical)} historical records")
    
    # Generate current traffic
    current = generator.generate_current_traffic()
    print(f"Generated current traffic for {len(current)} roads")
    
    # Generate predictions
    predictions = generator.generate_predictions(current, 3)
    print(f"Generated {len(predictions)} predictions")
    
    # Generate weather
    weather = generator.generate_weather()
    print(f"Current weather: {weather['condition']}, {weather['temperature']}°C")
