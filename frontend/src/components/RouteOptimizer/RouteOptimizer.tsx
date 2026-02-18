import React, { useState } from 'react';
import { apiService } from '../../services/api';
import type { Route, Coordinates } from '../../types';
import './RouteOptimizer.css';

interface RouteOptimizerProps {
  fullPage?: boolean;
}

const RouteOptimizer: React.FC<RouteOptimizerProps> = ({ fullPage = false }) => {
  const [origin, setOrigin] = useState('');
  const [destination, setDestination] = useState('');
  const [optimization, setOptimization] = useState<'fastest' | 'shortest' | 'eco'>('fastest');
  const [routes, setRoutes] = useState<Route[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedRoute, setSelectedRoute] = useState<Route | null>(null);

  const handleOptimize = async () => {
    if (!origin || !destination) {
      setError('Please enter both origin and destination');
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      // For demo, we'll use predefined coordinates
      // In production, you'd use geocoding
      const originCoords: Coordinates = getCoordinatesFromInput(origin);
      const destCoords: Coordinates = getCoordinatesFromInput(destination);

      const response = await apiService.optimizeRoute({
        origin: originCoords,
        destination: destCoords,
        optimization
      });

      if (response.success && response.data?.routes) {
        setRoutes(response.data.routes);
        setSelectedRoute(response.data.routes[0]);
      } else {
        setError('Could not find routes between these locations');
      }
    } catch (err) {
      setError('Failed to optimize route. Please try again.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const getCoordinatesFromInput = (input: string): Coordinates => {
    // Simplified demo - in production use geocoding
    const presets: { [key: string]: Coordinates } = {
      'times square': { lat: 40.7580, lng: -73.9855 },
      'central park': { lat: 40.7829, lng: -73.9654 },
      'grand central': { lat: 40.7527, lng: -73.9772 },
      'wall street': { lat: 40.7074, lng: -74.0113 },
      'empire state': { lat: 40.7484, lng: -73.9857 },
      ' Statue of Liberty': { lat: 40.6892, lng: -74.0445 },
      'brooklyn bridge': { lat: 40.7061, lng: -73.9969 },
      'jfk': { lat: 40.6413, lng: -73.7781 },
      'la guardia': { lat: 40.7769, lng: -73.8740 },
    };

    const key = input.toLowerCase();
    if (presets[key]) {
      return presets[key];
    }

    // Default coordinates if not found
    return { lat: 40.7580 + Math.random() * 0.02, lng: -73.9855 + Math.random() * 0.02 };
  };

  const getCongestionColor = (level: string): string => {
    switch (level) {
      case 'low': return '#10b981';
      case 'moderate': return '#f59e0b';
      case 'high': return '#ef4444';
      case 'severe': return '#7c2d12';
      default: return '#6b7280';
    }
  };

  return (
    <div className={`route-optimizer-container ${fullPage ? 'full-page' : ''}`}>
      <div className="optimizer-header">
        <h3>Route Optimizer</h3>
        <p>Find the best route based on current and predicted traffic</p>
      </div>

      <div className="optimizer-form">
        <div className="form-group">
          <label>Origin</label>
          <div className="input-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="10" r="3"/>
              <path d="M12 2a8 8 0 0 0-8 8c0 1.892.402 3.13 1.5 4.5L12 22l6.5-7.5c1.098-1.37 1.5-2.608 1.5-4.5a8 8 0 0 0-8-8z"/>
            </svg>
            <input
              type="text"
              placeholder="Enter origin (e.g., Times Square)"
              value={origin}
              onChange={(e) => setOrigin(e.target.value)}
            />
          </div>
        </div>

        <div className="form-group">
          <label>Destination</label>
          <div className="input-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 2L2 7l10 5 10-5-10-5z"/>
              <path d="M2 17l10 5 10-5"/>
              <path d="M2 12l10 5 10-5"/>
            </svg>
            <input
              type="text"
              placeholder="Enter destination (e.g., Central Park)"
              value={destination}
              onChange={(e) => setDestination(e.target.value)}
            />
          </div>
        </div>

        <div className="form-group">
          <label>Optimization Preference</label>
          <div className="optimization-options">
            <button
              className={`opt-btn ${optimization === 'fastest' ? 'active' : ''}`}
              onClick={() => setOptimization('fastest')}
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="10"/>
                <path d="M12 6v6l4 2"/>
              </svg>
              Fastest
            </button>
            <button
              className={`opt-btn ${optimization === 'shortest' ? 'active' : ''}`}
              onClick={() => setOptimization('shortest')}
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M3 12h4l3-9 4 18 3-9h4"/>
              </svg>
              Shortest
            </button>
            <button
              className={`opt-btn ${optimization === 'eco' ? 'active' : ''}`}
              onClick={() => setOptimization('eco')}
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M12 22c5.523 0 10-4.477 10-10S17.523 2 12 2 2 6.477 2 12s4.477 10 10 10z"/>
                <path d="M7 13l3 3 7-7"/>
              </svg>
              Eco
            </button>
          </div>
        </div>

        <button 
          className="optimize-btn" 
          onClick={handleOptimize}
          disabled={isLoading}
        >
          {isLoading ? (
            <>
              <div className="btn-spinner"></div>
              Finding Best Route...
            </>
          ) : (
            <>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="10"/>
                <path d="M12 8v4l2 2"/>
              </svg>
              Optimize Route
            </>
          )}
        </button>

        {error && <div className="error-message">{error}</div>}
      </div>

      {routes.length > 0 && (
        <div className="routes-results">
          <div className="results-header">
            <h4>Route Alternatives</h4>
            <span className="route-count">{routes.length} routes found</span>
          </div>

          <div className="routes-list">
            {routes.map((route) => (
              <div 
                key={route.route_id}
                className={`route-card ${selectedRoute?.route_id === route.route_id ? 'selected' : ''}`}
                onClick={() => setSelectedRoute(route)}
              >
                <div className="route-header">
                  <span className="route-number">Route {route.route_number}</span>
                  <span 
                    className="route-condition"
                    style={{ color: getCongestionColor(route.congestion_level) }}
                  >
                    {route.traffic_condition}
                  </span>
                </div>
                
                <div className="route-stats">
                  <div className="stat">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M3 12h4l3-9 4 18 3-9h4"/>
                    </svg>
                    <span>{route.estimated_time} min</span>
                  </div>
                  <div className="stat">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <circle cx="12" cy="12" r="10"/>
                      <path d="M16 12l-4-4-4 4"/>
                      <path d="M12 16V8"/>
                    </svg>
                    <span>{route.distance} km</span>
                  </div>
                  <div className="stat">
                    <span 
                      className="congestion-badge"
                      style={{ backgroundColor: getCongestionColor(route.congestion_level) }}
                    >
                      {route.avg_congestion}%
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {selectedRoute && (
            <div className="route-details">
              <h4>Route Details</h4>
              <div className="segments-list">
                {selectedRoute.segments.slice(0, 5).map((segment, index) => (
                  <div key={index} className="segment-item">
                    <div className="segment-dot"></div>
                    <div className="segment-info">
                      <span className="segment-name">{segment.road_name}</span>
                      <span className="segment-stats">
                        {segment.distance.toFixed(1)} km • {segment.travel_time.toFixed(0)} min
                      </span>
                    </div>
                    <span 
                      className="segment-congestion"
                      style={{ color: getCongestionColor(segment.congestion_level) }}
                    >
                      {segment.congestion_level}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default RouteOptimizer;
