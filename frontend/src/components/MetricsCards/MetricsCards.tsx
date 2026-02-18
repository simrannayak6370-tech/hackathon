import React from 'react';
import type { TrafficMetrics, WeatherData } from '../../types';
import './MetricsCards.css';

interface MetricsCardsProps {
  metrics: TrafficMetrics | null;
  weather: WeatherData | null;
  isLoading: boolean;
}

const MetricsCards: React.FC<MetricsCardsProps> = ({ metrics, weather, isLoading }) => {
  const getCongestionColor = (level: string): string => {
    switch (level) {
      case 'free': return '#10b981';
      case 'moderate': return '#f59e0b';
      case 'congested': return '#ef4444';
      case 'severe': return '#7c2d12';
      default: return '#6b7280';
    }
  };

  if (isLoading || !metrics) {
    return (
      <div className="metrics-cards-container">
        <div className="metrics-loading">
          <div className="loading-spinner"></div>
          <span>Loading metrics...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="metrics-cards-container">
      <div className="metrics-grid">
        {/* Congestion Index Card */}
        <div className="metric-card primary">
          <div className="metric-header">
            <span className="metric-label">Congestion Index</span>
            <div 
              className="metric-status"
              style={{ backgroundColor: getCongestionColor(metrics.status) }}
            >
              {metrics.status}
            </div>
          </div>
          <div className="metric-value">
            <span className="value">{metrics.congestion_index}</span>
            <span className="unit">/ 100</span>
          </div>
          <div className="metric-bar">
            <div 
              className="metric-bar-fill"
              style={{ 
                width: `${metrics.congestion_index}%`,
                backgroundColor: getCongestionColor(metrics.status)
              }}
            ></div>
          </div>
        </div>

        {/* Average Speed Card */}
        <div className="metric-card">
          <div className="metric-header">
            <span className="metric-label">Avg Speed</span>
          </div>
          <div className="metric-value">
            <span className="value">{metrics.avg_speed.toFixed(0)}</span>
            <span className="unit">mph</span>
          </div>
          <div className="metric-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10"/>
              <path d="M12 6v6l4 2"/>
            </svg>
          </div>
        </div>

        {/* Roads Affected Card */}
        <div className="metric-card">
          <div className="metric-header">
            <span className="metric-label">Roads Monitored</span>
          </div>
          <div className="metric-value">
            <span className="value">{metrics.total_roads}</span>
            <span className="unit">roads</span>
          </div>
          <div className="metric-breakdown">
            <span className="breakdown-item low">
              <i></i> {metrics.congestion_levels.low} Low
            </span>
            <span className="breakdown-item moderate">
              <i></i> {metrics.congestion_levels.moderate} Moderate
            </span>
            <span className="breakdown-item high">
              <i></i> {metrics.congestion_levels.high} High
            </span>
          </div>
        </div>

        {/* Weather Card */}
        <div className="metric-card weather">
          <div className="metric-header">
            <span className="metric-label">Weather</span>
          </div>
          <div className="weather-content">
            <div className="weather-temp">
              <span className="value">{weather?.temperature || '--'}</span>
              <span className="unit">°C</span>
            </div>
            <div className="weather-info">
              <span className="weather-condition">{weather?.condition || 'Unknown'}</span>
              <span className="weather-impact">
                Traffic Impact: {weather?.traffic_impact ? `${(weather.traffic_impact * 100).toFixed(0)}%` : 'N/A'}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MetricsCards;
