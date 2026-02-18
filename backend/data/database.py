"""
Database module for UrbanFlow AI Traffic Prediction System
Uses MongoDB for data storage.
"""

from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import os
import copy


def serialize_doc(doc):
    """
    Convert MongoDB document to JSON-serializable format.
    Converts ObjectId to string.
    """
    if doc is None:
        return None
    
    if isinstance(doc, list):
        return [serialize_doc(d) for d in doc]
    
    if isinstance(doc, dict):
        result = {}
        for key, value in doc.items():
            if isinstance(value, ObjectId):
                result[key] = str(value)
            elif isinstance(value, datetime):
                result[key] = value.isoformat()
            elif isinstance(value, dict):
                result[key] = serialize_doc(value)
            elif isinstance(value, list):
                result[key] = serialize_doc(value)
            else:
                result[key] = value
        return result
    
    return doc


class Database:
    """MongoDB database handler."""
    
    _instance = None
    _client = None
    _db = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize MongoDB connection."""
        if self._client is None:
            # Get MongoDB URI from environment or use default
            mongo_uri = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
            db_name = os.environ.get('MONGO_DB', 'urbanflow')
            
            try:
                self._client = MongoClient(mongo_uri)
                self._db = self._client[db_name]
                
                # Create indexes
                self._create_indexes()
                
                print(f"Connected to MongoDB: {db_name}")
            except Exception as e:
                print(f"MongoDB connection error: {e}")
                print("Using in-memory fallback mode")
                self._client = None
                self._db = None
    
    def _create_indexes(self):
        """Create database indexes for efficient queries."""
        if self._db is not None:
            # Traffic data indexes
            self._db.traffic_history.create_index([("timestamp", -1)])
            self._db.traffic_history.create_index([("road_id", 1), ("timestamp", -1)])
            
            # Predictions indexes
            self._db.predictions.create_index([("road_id", 1), ("predicted_time", 1)])
            self._db.predictions.create_index([("created_at", -1)])
            
            # Routes indexes
            self._db.route_history.create_index([("created_at", -1)])
            
            # Metrics indexes
            self._db.metrics.create_index([("timestamp", -1)])
    
    def insert_traffic_data(self, traffic_data):
        """Insert current traffic data."""
        if self._db is None:
            return False
            
        try:
            document = {
                "data": traffic_data,
                "timestamp": datetime.now(),
                "type": "current"
            }
            self._db.traffic_history.insert_one(document)
            return True
        except Exception as e:
            print(f"Error inserting traffic data: {e}")
            return False
    
    def insert_historical_data(self, historical_data):
        """Insert historical traffic data."""
        if self._db is None:
            return False
            
        try:
            documents = []
            for record in historical_data:
                record_copy = copy.deepcopy(record)
                record_copy['timestamp'] = datetime.fromisoformat(str(record_copy['timestamp']))
                documents.append(record_copy)
            
            if documents:
                self._db.traffic_history.insert_many(documents)
            return True
        except Exception as e:
            print(f"Error inserting historical data: {e}")
            return False
    
    def get_traffic_history(self, road_id=None, hours=24):
        """Get traffic history for a road or all roads."""
        if self._db is None:
            return []
            
        try:
            from datetime import timedelta
            cutoff = datetime.now() - timedelta(hours=hours)
            
            query = {"timestamp": {"$gte": cutoff}}
            if road_id:
                query["road_id"] = road_id
                
            cursor = self._db.traffic_history.find(query).sort("timestamp", -1)
            return list(cursor)
        except Exception as e:
            print(f"Error getting traffic history: {e}")
            return []
    
    def insert_predictions(self, predictions):
        """Insert traffic predictions."""
        if self._db is None:
            return False
            
        try:
            documents = []
            for pred in predictions:
                pred_copy = copy.deepcopy(pred)
                pred_copy['created_at'] = datetime.now()
                documents.append(pred_copy)
            
            if documents:
                self._db.predictions.insert_many(documents)
            return True
        except Exception as e:
            print(f"Error inserting predictions: {e}")
            return False
    
    def get_predictions(self, road_id=None, hours_ahead=3):
        """Get traffic predictions."""
        if self._db is None:
            return []
            
        try:
            query = {}
            if road_id:
                query["road_id"] = road_id
                
            cursor = self._db.predictions.find(query).sort("predicted_time", 1).limit(hours_ahead * 100)
            return list(cursor)
        except Exception as e:
            print(f"Error getting predictions: {e}")
            return []
    
    def insert_route_history(self, route_data):
        """Insert route optimization history."""
        if self._db is None:
            return False
            
        try:
            route_data = copy.deepcopy(route_data)
            route_data['created_at'] = datetime.now()
            self._db.route_history.insert_one(route_data)
            return True
        except Exception as e:
            print(f"Error inserting route history: {e}")
            return False
    
    def get_route_history(self, limit=10):
        """Get recent route history."""
        if self._db is None:
            return []
            
        try:
            cursor = self._db.route_history.find().sort("created_at", -1).limit(limit)
            return list(cursor)
        except Exception as e:
            print(f"Error getting route history: {e}")
            return []
    
    def insert_metrics(self, metrics):
        """Insert dashboard metrics."""
        if self._db is None:
            return False
            
        try:
            metrics = copy.deepcopy(metrics)
            metrics['timestamp'] = datetime.now()
            self._db.metrics.insert_one(metrics)
            return True
        except Exception as e:
            print(f"Error inserting metrics: {e}")
            return False
    
    def get_latest_metrics(self):
        """Get the latest metrics."""
        if self._db is None:
            return None
            
        try:
            return self._db.metrics.find_one(sort=[("timestamp", -1)])
        except Exception as e:
            print(f"Error getting latest metrics: {e}")
            return None
    
    def get_metrics_history(self, hours=24):
        """Get metrics history."""
        if self._db is None:
            return []
            
        try:
            from datetime import timedelta
            cutoff = datetime.now() - timedelta(hours=hours)
            
            cursor = self._db.metrics.find(
                {"timestamp": {"$gte": cutoff}}
            ).sort("timestamp", -1)
            return list(cursor)
        except Exception as e:
            print(f"Error getting metrics history: {e}")
            return []
    
    def insert_event(self, event):
        """Insert event data."""
        if self._db is None:
            return False
            
        try:
            event_doc = copy.deepcopy(event)
            self._db.events.insert_one(event_doc)
            return True
        except Exception as e:
            print(f"Error inserting event: {e}")
            return False
    
    def get_events(self, days=7):
        """Get upcoming events."""
        if self._db is None:
            return []
            
        try:
            from datetime import timedelta
            cutoff = datetime.now() + timedelta(days=days)
            
            cursor = self._db.events.find(
                {"date": {"$lte": cutoff.strftime("%Y-%m-%d")}}
            ).sort("date", 1)
            return list(cursor)
        except Exception as e:
            print(f"Error getting events: {e}")
            return []
    
    def close(self):
        """Close database connection."""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None


# Singleton instance
_db_instance = None

def get_database():
    """Get singleton database instance."""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance


if __name__ == "__main__":
    # Test the database connection
    db = get_database()
    print("Database module initialized")
