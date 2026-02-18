"""
Route Optimization Engine for UrbanFlow AI
Uses A* algorithm with traffic-aware pathfinding.
"""

import heapq
import math
import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional


class RoadNetwork:
    """Represents the road network graph."""
    
    def __init__(self):
        """Initialize the road network with nodes and edges."""
        self.nodes = {}
        self.edges = {}
        self._build_network()
    
    def _build_network(self):
        """Build a simplified Manhattan road network."""
        # Major intersection nodes (simplified grid)
        # Format: node_id -> (lat, lng, name)
        
        # Create a 5x5 grid of intersections
        streets = ["14th", "23rd", "34th", "42nd", "57th"]
        avenues = ["1st", "2nd", "3rd", "4th", "5th"]
        
        node_id = 0
        for i, street in enumerate(streets):
            for j, avenue in enumerate(avenues):
                lat = 40.77 - (i * 0.015)
                lng = -74.0 + (j * 0.008)
                
                node = {
                    'id': f"N{node_id:03d}",
                    'name': f"{street} St & {avenue} Ave",
                    'lat': lat,
                    'lng': lng,
                    'type': 'intersection'
                }
                self.nodes[node['id']] = node
                
                # Create edges to neighbors
                # Horizontal edges (east-west)
                if j < len(avenues) - 1:
                    self._add_edge(
                        f"N{node_id:03d}",
                        f"N{node_id + 1:03d}",
                        distance=0.5,  # km
                        road_name=f"{street} St",
                        speed_limit=30
                    )
                
                # Vertical edges (north-south)
                if i < len(streets) - 1:
                    self._add_edge(
                        f"N{node_id:03d}",
                        f"N{node_id + len(avenues):03d}",
                        distance=0.4,  # km
                        road_name=f"{avenue} Ave",
                        speed_limit=35
                    )
                
                node_id += 1
    
    def _add_edge(self, from_node: str, to_node: str, distance: float, 
                  road_name: str, speed_limit: int):
        """Add an edge to the network."""
        edge_id = f"E{from_node[1:]}_{to_node[1:]}"
        
        edge = {
            'id': edge_id,
            'from': from_node,
            'to': to_node,
            'distance': distance,
            'road_name': road_name,
            'speed_limit': speed_limit,
            'congestion': 50,  # Default congestion
            'travel_time': distance / (speed_limit / 60)  # minutes
        }
        
        # Store edge in both directions
        if from_node not in self.edges:
            self.edges[from_node] = []
        self.edges[from_node].append(edge)
        
        # Reverse edge
        reverse_edge = edge.copy()
        reverse_edge['id'] = f"E{to_node[1:]}_{from_node[1:]}"
        reverse_edge['from'] = to_node
        reverse_edge['to'] = from_node
        
        if to_node not in self.edges:
            self.edges[to_node] = []
        self.edges[to_node].append(reverse_edge)
    
    def update_congestion(self, road_congestion_data: List[Dict]):
        """Update congestion levels on edges based on traffic data."""
        # Simplified: random congestion for demo
        for from_node, edges in self.edges.items():
            for edge in edges:
                # Use node ID hash for deterministic but varied congestion
                node_hash = int(from_node[1:]) + int(edge['to'][1:])
                base_congestion = (node_hash % 60) + 20
                
                edge['congestion'] = base_congestion
                
                # Adjust travel time based on congestion
                congestion_factor = 1 + (base_congestion / 100) * 0.5
                edge['travel_time'] = (edge['distance'] / (edge['speed_limit'] / 60)) * congestion_factor
    
    def get_node(self, node_id: str) -> Optional[Dict]:
        """Get node by ID."""
        return self.nodes.get(node_id)
    
    def get_neighbors(self, node_id: str) -> List[Dict]:
        """Get neighboring nodes and edge info."""
        return self.edges.get(node_id, [])


class RouteOptimizer:
    """A* based route optimization with traffic awareness."""
    
    def __init__(self):
        """Initialize the route optimizer."""
        self.network = RoadNetwork()
        self.max_alternatives = 3
    
    def update_traffic(self, traffic_data: List[Dict]):
        """Update the network with current traffic data."""
        self.network.update_congestion(traffic_data)
    
    def find_route(self, origin: Tuple[float, float], destination: Tuple[float, float],
                   optimization: str = 'fastest') -> List[Dict]:
        """
        Find optimal route from origin to destination.
        
        Args:
            origin: (lat, lng) tuple
            destination: (lat, lng) tuple
            optimization: 'fastest', 'shortest', or 'eco'
            
        Returns:
            List of route alternatives
        """
        # Find nearest nodes to origin and destination
        start_node = self._find_nearest_node(origin)
        end_node = self._find_nearest_node(destination)
        
        if not start_node or not end_node:
            return []
        
        # Find primary route
        primary_route = self._astar(start_node['id'], end_node['id'], optimization)
        
        if not primary_route:
            return []
        
        # Generate alternatives by modifying the path
        routes = [primary_route]
        
        # Generate alternative routes
        for i in range(self.max_alternatives - 1):
            alt_route = self._generate_alternative(start_node['id'], end_node['id'], 
                                                    primary_route, optimization)
            if alt_route:
                routes.append(alt_route)
        
        # Format and return routes
        return self._format_routes(routes, optimization)
    
    def _find_nearest_node(self, coord: Tuple[float, float]) -> Optional[Dict]:
        """Find the nearest node to a coordinate."""
        lat, lng = coord
        min_distance = float('inf')
        nearest = None
        
        for node in self.network.nodes.values():
            distance = math.sqrt((node['lat'] - lat)**2 + (node['lng'] - lng)**2)
            if distance < min_distance:
                min_distance = distance
                nearest = node
        
        return nearest
    
    def _heuristic(self, node_id: str, goal_id: str) -> float:
        """A* heuristic: straight-line distance to goal."""
        node = self.network.get_node(node_id)
        goal = self.network.get_node(goal_id)
        
        if not node or not goal:
            return 0
        
        # Use Manhattan distance
        return abs(node['lat'] - goal['lat']) + abs(node['lng'] - goal['lng'])
    
    def _astar(self, start_id: str, goal_id: str, optimization: str = 'fastest') -> Optional[List[Dict]]:
        """
        A* pathfinding algorithm.
        
        Args:
            start_id: Starting node ID
            goal_id: Goal node ID
            optimization: 'fastest', 'shortest', or 'eco'
            
        Returns:
            Path as list of edges
        """
        # Priority queue: (f_score, node_id, path)
        open_set = [(0, start_id, [])]
        closed_set = set()
        
        while open_set:
            f_score, current_id, path = heapq.heappop(open_set)
            
            if current_id in closed_set:
                continue
            
            if current_id == goal_id:
                return path
            
            closed_set.add(current_id)
            
            # Explore neighbors
            neighbors = self.network.get_neighbors(current_id)
            
            for edge in neighbors:
                if edge['to'] in closed_set:
                    continue
                
                # Calculate g score (cost so far)
                if optimization == 'fastest':
                    g_score = edge['travel_time']
                elif optimization == 'shortest':
                    g_score = edge['distance']
                else:  # eco
                    # Eco prioritizes less congested routes
                    g_score = edge['distance'] * (1 + edge['congestion'] / 200)
                
                # Calculate f score (g + h)
                f = f_score + g_score + self._heuristic(edge['to'], goal_id) * 0.1
                
                # Add to open set
                new_path = path + [edge]
                heapq.heappush(open_set, (f, edge['to'], new_path))
        
        return None
    
    def _generate_alternative(self, start_id: str, goal_id: str, 
                               primary_route: List[Dict], optimization: str) -> Optional[List[Dict]]:
        """Generate an alternative route by avoiding some edges from primary route."""
        if not primary_route or len(primary_route) < 3:
            return None
        
        # Try to find a route that avoids some of the primary route
        # This is a simplified version - in production would use more sophisticated methods
        avoided_edges = set(random.sample([e['id'] for e in primary_route], 
                                           min(2, len(primary_route) // 2)))
        
        # Temporarily adjust edge costs
        original_costs = {}
        for edge in primary_route:
            if edge['id'] in avoided_edges:
                original_costs[edge['id']] = edge.get('travel_time', edge['distance'])
                edge['travel_time'] = edge.get('travel_time', edge['distance']) * 3
                edge['distance'] = edge['distance'] * 3
        
        # Find alternative route
        alt_route = self._astar(start_id, goal_id, optimization)
        
        # Restore original costs
        for edge in primary_route:
            if edge['id'] in original_costs:
                edge['travel_time'] = original_costs[edge['id']]
                edge['distance'] = original_costs[edge['id']] / 3
        
        # If alternative is too similar to primary, return None
        if alt_route:
            alt_edge_ids = set(e['id'] for e in alt_route)
            primary_edge_ids = set(e['id'] for e in primary_route)
            
            if len(alt_edge_ids.intersection(primary_edge_ids)) > len(primary_edge_ids) * 0.7:
                return None
        
        return alt_route
    
    def _format_routes(self, routes: List[List[Dict]], optimization: str) -> List[Dict]:
        """Format routes for API response."""
        formatted_routes = []
        
        for i, route in enumerate(routes):
            if not route:
                continue
            
            total_distance = sum(e['distance'] for e in route)
            total_time = sum(e['travel_time'] for e in route)
            avg_congestion = sum(e['congestion'] for e in route) / len(route)
            
            # Get route segments
            segments = []
            for edge in route:
                segments.append({
                    'edge_id': edge['id'],
                    'from': self.network.get_node(edge['from']),
                    'to': self.network.get_node(edge['to']),
                    'road_name': edge['road_name'],
                    'distance': edge['distance'],
                    'travel_time': edge['travel_time'],
                    'congestion': edge['congestion'],
                    'congestion_level': self._get_congestion_level(edge['congestion'])
                })
            
            formatted_routes.append({
                'route_id': f"route_{i+1}",
                'route_number': i + 1,
                'optimization': optimization,
                'distance': round(total_distance, 2),
                'distance_unit': 'km',
                'estimated_time': round(total_time, 1),
                'time_unit': 'minutes',
                'avg_congestion': round(avg_congestion, 1),
                'congestion_level': self._get_congestion_level(avg_congestion),
                'segments': segments,
                'traffic_condition': self._get_traffic_condition(avg_congestion)
            })
        
        return formatted_routes
    
    def _get_congestion_level(self, congestion: float) -> str:
        """Convert congestion to level."""
        if congestion < 25:
            return "low"
        elif congestion < 50:
            return "moderate"
        elif congestion < 75:
            return "high"
        else:
            return "severe"
    
    def _get_traffic_condition(self, congestion: float) -> str:
        """Get human-readable traffic condition."""
        if congestion < 25:
            return "Free flow"
        elif congestion < 50:
            return "Light traffic"
        elif congestion < 75:
            return "Heavy traffic"
        else:
            return "Severe congestion"


# Singleton instance
_route_optimizer = None

def get_route_optimizer() -> RouteOptimizer:
    """Get singleton route optimizer instance."""
    global _route_optimizer
    if _route_optimizer is None:
        _route_optimizer = RouteOptimizer()
    return _route_optimizer


if __name__ == "__main__":
    # Test the route optimizer
    optimizer = get_route_optimizer()
    
    # Test route finding
    origin = (40.76, -74.00)  # Near 14th Street
    destination = (40.72, -73.98)  # Near 34th Street
    
    routes = optimizer.find_route(origin, destination, 'fastest')
    
    print(f"Found {len(routes)} route alternatives:")
    for route in routes:
        print(f"\nRoute {route['route_number']} ({route['optimization']}):")
        print(f"  Distance: {route['distance']} {route['distance_unit']}")
        print(f"  Time: {route['estimated_time']} {route['time_unit']}")
        print(f"  Avg Congestion: {route['avg_congestion']}% ({route['congestion_level']})")
        print(f"  Traffic: {route['traffic_condition']}")
