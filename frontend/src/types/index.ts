/**
 * TypeScript type definitions for UrbanFlow AI
 */

// Traffic Types
export interface TrafficData {
  road_id: string;
  road_name: string;
  type: string;
  lanes: number;
  speed_limit: number;
  current_speed: number;
  congestion: number;
  congestion_level: CongestionLevel;
  volume: number;
  coordinates: [number, number][];
  last_updated: string;
}

export type CongestionLevel = 'low' | 'moderate' | 'high' | 'severe';

export interface TrafficPrediction {
  road_id: string;
  road_name: string;
  predicted_time: string;
  hour_ahead: number;
  congestion: number;
  confidence: number;
  congestion_level: CongestionLevel;
  current_speed: number;
  predicted_speed: number;
}

export interface RoadPrediction {
  road_id: string;
  road_name: string;
  predictions: TrafficPrediction[];
}

export interface HeatmapData {
  road_id: string;
  road_name: string;
  congestion: number;
  congestion_level: CongestionLevel;
  coordinates: [number, number][];
  lat: number;
  lng: number;
}

// Route Types
export interface Coordinates {
  lat: number;
  lng: number;
}

export interface RouteSegment {
  edge_id: string;
  from: {
    id: string;
    name: string;
    lat: number;
    lng: number;
  };
  to: {
    id: string;
    name: string;
    lat: number;
    lng: number;
  };
  road_name: string;
  distance: number;
  travel_time: number;
  congestion: number;
  congestion_level: CongestionLevel;
}

export interface Route {
  route_id: string;
  route_number: number;
  optimization: 'fastest' | 'shortest' | 'eco';
  distance: number;
  distance_unit: string;
  estimated_time: number;
  time_unit: string;
  avg_congestion: number;
  congestion_level: CongestionLevel;
  segments: RouteSegment[];
  traffic_condition: string;
  predictions?: TrafficPrediction[];
  co2_estimate_kg?: number;
  fuel_estimate_l?: number;
}

export interface RouteRequest {
  origin: Coordinates;
  destination: Coordinates;
  optimization?: 'fastest' | 'shortest' | 'eco';
}

export interface RouteResponse {
  success: boolean;
  timestamp: string;
  origin: Coordinates;
  destination: Coordinates;
  optimization: string;
  routes: Route[];
  count: number;
}

// Weather Types
export interface WeatherData {
  city: string;
  temperature: number;
  feels_like: number;
  humidity: number;
  wind_speed: number;
  condition: string;
  description: string;
  icon: string;
  traffic_impact: number;
  timestamp: string;
}

export interface WeatherForecast {
  hour: number;
  temperature: number;
  condition: string;
  traffic_impact: number;
}

export interface WeatherAlert {
  type: string;
  severity: 'low' | 'moderate' | 'high';
  title: string;
  description: string;
  recommendation: string;
}

export interface WeatherImpact {
  overall_impact: number;
  description: string;
  factors: Array<{
    factor: number;
    description: string;
  }>;
  recommendations: string[];
}

// Metrics Types
export interface TrafficMetrics {
  timestamp: string;
  avg_congestion: number;
  congestion_index: number;
  avg_speed: number;
  total_roads: number;
  congestion_levels: {
    low: number;
    moderate: number;
    high: number;
    severe: number;
  };
  weather: {
    condition: string;
    temperature: number;
    traffic_impact: number;
  };
  status: 'free' | 'moderate' | 'congested' | 'severe';
}

// API Response Types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  timestamp: string;
}

// App State Types
export interface AppState {
  currentView: 'dashboard' | 'predictions' | 'routes' | 'analytics';
  selectedCity: string;
  isLoading: boolean;
  lastUpdated: string | null;
}

// Event Types
export interface TrafficEvent {
  id: string;
  name: string;
  type: string;
  location: { lat: number; lng: number };
  date: string;
  time: string;
  expected_attendance: number;
  impact_radius: number;
}
