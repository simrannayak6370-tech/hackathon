import React, { useState, useEffect } from 'react';
import Header from './components/Header/Header';
import TrafficMap from './components/TrafficMap/TrafficMap';
import PredictionChart from './components/PredictionChart/PredictionChart';
import RouteOptimizer from './components/RouteOptimizer/RouteOptimizer';
import MetricsCards from './components/MetricsCards/MetricsCards';
import { apiService } from './services/api';
import type { TrafficData, TrafficMetrics, WeatherData, RoadPrediction } from './types';
import './App.css';

const App: React.FC = () => {
  const [currentView, setCurrentView] = useState<'dashboard' | 'predictions' | 'routes' | 'analytics'>('dashboard');
  const [trafficData, setTrafficData] = useState<TrafficData[]>([]);
  const [metrics, setMetrics] = useState<TrafficMetrics | null>(null);
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [predictions, setPredictions] = useState<RoadPrediction[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);

  useEffect(() => {
    fetchData();
    // Refresh data every 30 seconds
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      setIsLoading(true);
      setError(null);

      // Fetch all data in parallel
      const [trafficRes, metricsRes, weatherRes, predictionsRes] = await Promise.all([
        apiService.getCurrentTraffic(),
        apiService.getTrafficMetrics(),
        apiService.getCurrentWeather(),
        apiService.getPredictedTraffic(3)
      ]);

      if (trafficRes.success && trafficRes.data) {
        setTrafficData(trafficRes.data);
      }

      if (metricsRes.success && metricsRes.data) {
        setMetrics(metricsRes.data);
      }

      if (weatherRes.success && weatherRes.data) {
        setWeather(weatherRes.data);
      }

      if (predictionsRes.success && predictionsRes.data) {
        setPredictions(predictionsRes.data);
      }

      setLastUpdated(new Date().toLocaleTimeString());
    } catch (err) {
      console.error('Error fetching data:', err);
      setError('Failed to fetch data. Please make sure the backend is running.');
    } finally {
      setIsLoading(false);
    }
  };

  const renderContent = () => {
    switch (currentView) {
      case 'dashboard':
        return (
          <div className="dashboard-grid">
            <div className="map-section">
              <TrafficMap trafficData={trafficData} isLoading={isLoading} />
            </div>
            <div className="metrics-section">
              <MetricsCards metrics={metrics} weather={weather} isLoading={isLoading} />
            </div>
            <div className="prediction-section">
              <PredictionChart predictions={predictions} isLoading={isLoading} />
            </div>
            <div className="route-section">
              <RouteOptimizer />
            </div>
          </div>
        );
      case 'predictions':
        return (
          <div className="predictions-view">
            <h2>Congestion Predictions</h2>
            <PredictionChart predictions={predictions} isLoading={isLoading} fullPage />
          </div>
        );
      case 'routes':
        return (
          <div className="routes-view">
            <h2>Route Optimization</h2>
            <RouteOptimizer fullPage />
          </div>
        );
      case 'analytics':
        return (
          <div className="analytics-view">
            <h2>Analytics</h2>
            <div className="analytics-placeholder">
              <p>Advanced analytics and historical data analysis coming soon.</p>
            </div>
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="app">
      <Header 
        currentView={currentView} 
        onViewChange={setCurrentView}
        lastUpdated={lastUpdated}
        isLoading={isLoading}
      />
      
      <main className="main-content">
        {error && (
          <div className="error-banner">
            <span>{error}</span>
            <button onClick={() => setError(null)}>×</button>
          </div>
        )}
        
        {renderContent()}
      </main>

      <footer className="footer">
        <div className="footer-content">
          <span className="footer-status">
            <span className={`status-indicator ${isLoading ? 'loading' : 'active'}`}></span>
            {isLoading ? 'Updating...' : 'System Active'}
          </span>
          <span className="footer-version">UrbanFlow AI v1.0.0</span>
          <span className="footer-updated">
            {lastUpdated ? `Last updated: ${lastUpdated}` : 'Loading...'}
          </span>
        </div>
      </footer>
    </div>
  );
};

export default App;
