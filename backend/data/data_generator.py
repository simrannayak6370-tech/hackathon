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
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config


class TrafficDataGenerator:
    """Generates realistic simulated traffic data."""
    
    def __init__(self, seed=42, city=None):
        """Initialize the data generator with a seed for reproducibility."""
        np.random.seed(seed)
        random.seed(seed)
        self.seed = seed
        
        # Get city from config
        config = Config()
        self.city = city if city else config.DEFAULT_CITY
        self.city_coords = config.CITY_COORDINATES.get(self.city, config.CITY_COORDINATES[config.DEFAULT_CITY])
        
        # Define major roads for the specified city (simplified grid)
        self.roads = self._generate_road_network()
        
        # Define major intersections
        self.intersections = self._generate_intersections()
        
        # Events data - generate city-specific events
        self.events = self._generate_events()
        
    def _generate_road_network(self):
        """Generate a simplified road network based on city coordinates."""
        roads = []
        
        # Get base coordinates from city
        base_lat = self.city_coords.get("lat", 40.7128)
        base_lng = self.city_coords.get("lng", -74.0060)
        
        # Define road names based on city type
        if self.city in ["Bhubaneswar", "Cuttack", "Berhampur", "Puri", "Balasore", "Bhadrak"]:
            # Odisha cities - use local road names
            major_horizontal = [
                {"name": "Main Road", "lanes": 3, "speed_limit": 30},
                {"name": "Station Road", "lanes": 2, "speed_limit": 25},
                {"name": "Civil Road", "lanes": 2, "speed_limit": 25},
                {"name": "High Street", "lanes": 3, "speed_limit": 30},
                {"name": "MG Road", "lanes": 2, "speed_limit": 25},
                {"name": "Ring Road", "lanes": 3, "speed_limit": 40},
            ]
            major_vertical = [
                {"name": "Grand Road", "lanes": 2, "speed_limit": 25},
                {"name": "Market Road", "lanes": 2, "speed_limit": 25},
                {"name": "Temple Road", "lanes": 2, "speed_limit": 25},
                {"name": "Hospital Road", "lanes": 2, "speed_limit": 25},
                {"name": "College Road", "lanes": 2, "speed_limit": 30},
                {"name": "Bypass Road", "lanes": 3, "speed_limit": 40},
            ]
        elif self.city in ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune"]:
            # Other Indian cities
            major_horizontal = [
                {"name": "MG Road", "lanes": 3, "speed_limit": 30},
                {"name": "Link Road", "lanes": 2, "speed_limit": 25},
                {"name": "Highway", "lanes": 4, "speed_limit": 40},
                {"name": "Main Street", "lanes": 3, "speed_limit": 30},
                {"name": "Ring Road", "lanes": 3, "speed_limit": 35},
                {"name": "Expressway", "lanes": 4, "speed_limit": 50},
            ]
            major_vertical = [
                {"name": "Broadway", "lanes": 2, "speed_limit": 25},
                {"name": "Avenue Road", "lanes": 2, "speed_limit": 25},
                {"name": "Station Road", "lanes": 2, "speed_limit": 25},
                {"name": "Market Road", "lanes": 2, "speed_limit": 25},
                {"name": "College Road", "lanes": 2, "speed_limit": 30},
                {"name": "Bypass Road", "lanes": 3, "speed_limit": 40},
            ]
        else:
            # US cities - use standard names
            major_horizontal = [
                {"name": "Main Street", "lanes": 3, "speed_limit": 30},
                {"name": "1st Avenue", "lanes": 2, "speed_limit": 25},
                {"name": "2nd Avenue", "lanes": 2, "speed_limit": 25},
                {"name": "3rd Avenue", "lanes": 3, "speed_limit": 30},
                {"name": "4th Avenue", "lanes": 2, "speed_limit": 25},
                {"name": "5th Avenue", "lanes": 3, "speed_limit": 30},
            ]
            major_vertical = [
                {"name": "Broadway", "lanes": 3, "speed_limit": 30},
                {"name": "Park Avenue", "lanes": 3, "speed_limit": 30},
                {"name": "Lexington Avenue", "lanes": 2, "speed_limit": 25},
                {"name": "Madison Avenue", "lanes": 2, "speed_limit": 25},
                {"name": "5th Street", "lanes": 2, "speed_limit": 25},
                {"name": "6th Street", "lanes": 2, "speed_limit": 25},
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
                    "coordinates": self._get_road_coordinates(h["name"], "horizontal", i, base_lat, base_lng)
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
                    "coordinates": self._get_road_coordinates(v["name"], "vertical", i, base_lat, base_lng)
                })
                road_id += 1
                
        return roads
    
    def _get_road_coordinates(self, road_name, road_type, segment, base_lat, base_lng):
        """Get coordinates for a road segment based on city."""
        # Generate coordinates relative to the city's base coordinates
        if road_type == "horizontal":
            lat = base_lat - (segment * 0.008)
            return [(lat, base_lng - 0.02), (lat, base_lng + 0.02)]
        else:
            lng = base_lng - 0.02 + (segment * 0.008)
            return [(base_lat + 0.04, lng), (base_lat - 0.04, lng)]
    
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
        """Generate simulated events that affect traffic based on city."""
        base_lat = self.city_coords.get("lat", 40.7128)
        base_lng = self.city_coords.get("lng", -74.0060)
        
        # Generate city-specific events
        events = []
        
        if self.city in ["Bhubaneswar"]:
            # Odisha capital events
            events = [
                {
                    "id": "E001",
                    "name": "Ekamra Festival",
                    "type": "festival",
                    "location": {"lat": 20.2949, "lng": 85.8114},
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "time": "18:00",
                    "expected_attendance": 15000,
                    "impact_radius": 1.5
                },
                {
                    "id": "E002",
                    "name": "Naveen Patnaik Rally",
                    "type": "political",
                    "location": {"lat": 20.2695, "lng": 85.8989},
                    "date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"),
                    "time": "10:00",
                    "expected_attendance": 25000,
                    "impact_radius": 2.0
                },
                {
                    "id": "E003",
                    "name": "Odisha Liberation Day",
                    "type": "celebration",
                    "location": {"lat": 20.2949, "lng": 85.8114},
                    "date": (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d"),
                    "time": "09:00",
                    "expected_attendance": 10000,
                    "impact_radius": 1.0
                }
            ]
        elif self.city in ["Cuttack"]:
            events = [
                {
                    "id": "E001",
                    "name": "Durga Puja Festival",
                    "type": "festival",
                    "location": {"lat": 20.4625, "lng": 85.8830},
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "time": "18:00",
                    "expected_attendance": 30000,
                    "impact_radius": 2.0
                },
                {
                    "id": "E002",
                    "name": "Cuttack Book Fair",
                    "type": "exhibition",
                    "location": {"lat": 20.4712, "lng": 85.9063},
                    "date": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"),
                    "time": "10:00",
                    "expected_attendance": 8000,
                    "impact_radius": 1.0
                }
            ]
        elif self.city == "Mumbai":
            events = [
                {
                    "id": "E001",
                    "name": "Bollywood Awards",
                    "type": "concert",
                    "location": {"lat": 19.0760, "lng": 72.8777},
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "time": "19:00",
                    "expected_attendance": 20000,
                    "impact_radius": 1.5
                },
                {
                    "id": "E002",
                    "name": "Mumbai Marathon",
                    "type": "sports",
                    "location": {"lat": 18.9388, "lng": 72.8354},
                    "date": (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d"),
                    "time": "05:00",
                    "expected_attendance": 50000,
                    "impact_radius": 3.0
                }
            ]
        else:
            # Default events for other cities
            events = [
                {
                    "id": "E001",
                    "name": f"{self.city} City Festival",
                    "type": "festival",
                    "location": {"lat": base_lat, "lng": base_lng},
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "time": "18:00",
                    "expected_attendance": 15000,
                    "impact_radius": 1.5
                },
                {
                    "id": "E002",
                    "name": f"{self.city} Tech Conference",
                    "type": "conference",
                    "location": {"lat": base_lat + 0.01, "lng": base_lng + 0.01},
                    "date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"),
                    "time": "09:00",
                    "expected_attendance": 5000,
                    "impact_radius": 1.0
                },
                {
                    "id": "E003",
                    "name": f"{self.city} Sports Event",
                    "type": "sports",
                    "location": {"lat": base_lat - 0.01, "lng": base_lng - 0.01},
                    "date": (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d"),
                    "time": "15:00",
                    "expected_attendance": 10000,
                    "impact_radius": 2.0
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
    
    def generate_weather(self, city=None):
        """Generate current weather conditions (simulated)."""
        # Use the provided city or fall back to the instance city
        target_city = city if city else self.city
        
        # Get city coordinates
        config = Config()
        city_coords = config.CITY_COORDINATES.get(target_city, config.CITY_COORDINATES[config.DEFAULT_CITY])
        
        # Adjust temperature based on location (Indian cities tend to be warmer)
        if target_city in ["Mumbai", "Delhi", "Kolkata", "Chennai", "Hyderabad", "Pune"]:
            temp_range = (20, 35)
        elif target_city in ["Bhubaneswar", "Cuttack", "Berhampur", "Puri", "Balasore", "Bhadrak"]:
            # Odisha cities - tropical climate
            temp_range = (22, 38)
        else:
            temp_range = (15, 25)
        
        # Simulate realistic weather
        conditions = [
            {"main": "Clear", "description": "clear sky", "icon": "01d"},
            {"main": "Clouds", "description": "few clouds", "icon": "02d"},
            {"main": "Rain", "description": "light rain", "icon": "10d"},
        ]
        
        # Monsoon season for Indian cities
        if target_city in ["Mumbai", "Kolkata", "Chennai", "Bhubaneswar", "Cuttack", "Puri", "Balasore", "Bhadrak"]:
            conditions.append({"main": "Monsoon", "description": "heavy rain", "icon": "09d"})
            condition = random.choices(conditions, weights=[0.2, 0.25, 0.3, 0.25])[0]
        else:
            condition = random.choices(conditions, weights=[0.4, 0.35, 0.25])[0]
        
        temp = random.randint(*temp_range)
        
        return {
            "city": target_city,
            "temperature": temp,
            "feels_like": temp - 2,
            "humidity": random.randint(50, 90) if "Rain" in condition["main"] or "Monsoon" in condition["main"] else random.randint(40, 70),
            "wind_speed": random.randint(5, 25),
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
    
    def get_events(self):
        """Get simulated events that affect traffic."""
        return self.events
    
    def get_city(self):
        """Get the current city."""
        return self.city
    
    def get_city_coordinates(self):
        """Get the coordinates of the current city."""
        return self.city_coords
    
    @staticmethod
    def get_available_cities():
        """Get list of available cities."""
        config = Config()
        return list(config.CITY_COORDINATES.keys())


class WeatherSimulator:
    """Simulates weather conditions and their impact on traffic."""
    
    def __init__(self, city=None):
        self.conditions = [
            "Clear", "Clouds", "Rain", "Snow", "Fog", "Monsoon"
        ]
        self.city = city
        
    def get_current_weather(self):
        """Get simulated current weather."""
        return TrafficDataGenerator(city=self.city).generate_weather()
    
    def get_forecast(self, hours=24):
        """Get weather forecast."""
        forecast = []
        base = TrafficDataGenerator(city=self.city).generate_weather()
        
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


# Singleton instance with default city
_data_generator = None
_default_city = "New York"

def get_data_generator(city=None):
    """Get singleton data generator instance for a specific city."""
    global _data_generator, _default_city
    
    # If a different city is requested, create a new instance
    if city and city != _default_city:
        return TrafficDataGenerator(city=city)
    
    if _data_generator is None:
        _data_generator = TrafficDataGenerator(city=_default_city)
    return _data_generator

def set_default_city(city):
    """Set the default city for the data generator."""
    global _data_generator, _default_city
    _default_city = city
    _data_generator = TrafficDataGenerator(city=city)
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
