import React, { useEffect, useRef } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from 'react-leaflet';
import type { TrafficData } from '../../types';
import 'leaflet/dist/leaflet.css';
import './TrafficMap.css';

interface TrafficMapProps {
  trafficData: TrafficData[];
  isLoading: boolean;
}

// Component to update map center
const MapUpdater: React.FC = () => {
  const map = useMap();
  
  useEffect(() => {
    // Center on New York
    map.setView([40.7580, -73.9855], 13);
  }, [map]);
  
  return null;
};

const TrafficMap: React.FC<TrafficMapProps> = ({ trafficData, isLoading }) => {
  const getCongestionColor = (level: string): string => {
    switch (level) {
      case 'low': return '#10b981';
      case 'moderate': return '#f59e0b';
      case 'high': return '#ef4444';
      case 'severe': return '#7c2d12';
      default: return '#6b7280';
    }
  };

  const getCongestionRadius = (congestion: number): number => {
    return Math.max(15, Math.min(40, congestion / 3));
  };

  return (
    <div className="traffic-map-container">
      <div className="map-header">
        <h3>Live Traffic Heatmap</h3>
        <div className="map-legend">
          <div className="legend-item">
            <span className="legend-dot" style={{ background: '#10b981' }}></span>
            Low
          </div>
          <div className="legend-item">
            <span className="legend-dot" style={{ background: '#f59e0b' }}></span>
            Moderate
          </div>
          <div className="legend-item">
            <span className="legend-dot" style={{ background: '#ef4444' }}></span>
            High
          </div>
          <div className="legend-item">
            <span className="legend-dot" style={{ background: '#7c2d12' }}></span>
            Severe
          </div>
        </div>
      </div>

      <div className="map-wrapper">
        {isLoading && (
          <div className="map-loading">
            <div className="loading-spinner"></div>
            <span>Loading traffic data...</span>
          </div>
        )}
        
        <MapContainer
          center={[40.7580, -73.9855]}
          zoom={13}
          className="leaflet-map"
          zoomControl={true}
        >
          <MapUpdater />
          
          {/* Dark theme map tiles */}
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
          />
          
          {/* Traffic markers */}
          {trafficData.map((road, index) => {
            if (!road.coordinates || road.coordinates.length < 2) return null;
            
            const centerLat = (road.coordinates[0][0] + road.coordinates[1][0]) / 2;
            const centerLng = (road.coordinates[0][1] + road.coordinates[1][1]) / 2;
            
            return (
              <CircleMarker
                key={road.road_id}
                center={[centerLat, centerLng]}
                radius={getCongestionRadius(road.congestion)}
                pathOptions={{
                  fillColor: getCongestionColor(road.congestion_level),
                  fillOpacity: 0.7,
                  color: getCongestionColor(road.congestion_level),
                  weight: 2,
                }}
              >
                <Popup>
                  <div className="popup-content">
                    <h4>{road.road_name}</h4>
                    <div className="popup-stats">
                      <div className="popup-stat">
                        <span className="stat-label">Congestion</span>
                        <span className="stat-value" style={{ color: getCongestionColor(road.congestion_level) }}>
                          {road.congestion.toFixed(0)}%
                        </span>
                      </div>
                      <div className="popup-stat">
                        <span className="stat-label">Speed</span>
                        <span className="stat-value">{road.current_speed.toFixed(0)} mph</span>
                      </div>
                      <div className="popup-stat">
                        <span className="stat-label">Level</span>
                        <span className="stat-value">{road.congestion_level}</span>
                      </div>
                    </div>
                  </div>
                </Popup>
              </CircleMarker>
            );
          })}
        </MapContainer>
      </div>
    </div>
  );
};

export default TrafficMap;
