import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  Area,
  ComposedChart
} from 'recharts';
import type { RoadPrediction } from '../../types';
import './PredictionChart.css';

interface PredictionChartProps {
  predictions: RoadPrediction[];
  isLoading: boolean;
  fullPage?: boolean;
}

const PredictionChart: React.FC<PredictionChartProps> = ({ 
  predictions, 
  isLoading,
  fullPage = false 
}) => {
  // Transform predictions data for chart
  const chartData = React.useMemo(() => {
    if (!predictions || predictions.length === 0) {
      return [];
    }

    // Group predictions by road and create time series
    const data: any[] = [];
    const hours = ['Now', '+1h', '+2h', '+3h'];

    // Get first 5 roads for display
    const displayRoads = predictions.slice(0, 5);

    displayRoads.forEach((road) => {
      road.predictions.forEach((pred, index) => {
        const existing = data.find(d => d.hour === hours[index]);
        if (existing) {
          existing[road.road_name] = pred.congestion;
        } else {
          data.push({
            hour: hours[index],
            [road.road_name]: pred.congestion
          });
        }
      });
    });

    return data;
  }, [predictions]);

  const getCongestionColor = (value: number): string => {
    if (value < 25) return '#10b981';
    if (value < 50) return '#f59e0b';
    if (value < 75) return '#ef4444';
    return '#7c2d12';
  };

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="chart-tooltip">
          <p className="tooltip-label">{label}</p>
          {payload.map((entry: any, index: number) => (
            <p key={index} className="tooltip-value" style={{ color: entry.color }}>
              {entry.name}: {entry.value?.toFixed(1)}%
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  return (
    <div className={`prediction-chart-container ${fullPage ? 'full-page' : ''}`}>
      <div className="chart-header">
        <h3>Congestion Predictions (Next 3 Hours)</h3>
        <div className="chart-legend">
          <span className="legend-text">
            AI-powered predictions with {predictions[0]?.predictions[0]?.confidence || 85}% confidence
          </span>
        </div>
      </div>

      <div className="chart-wrapper">
        {isLoading ? (
          <div className="chart-loading">
            <div className="loading-spinner"></div>
            <span>Loading predictions...</span>
          </div>
        ) : chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={fullPage ? 400 : 250}>
            <ComposedChart data={chartData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
              <defs>
                <linearGradient id="colorGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#00d4aa" stopOpacity={0.3}/>
                  <stop offset="95%" stopColor="#00d4aa" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
              <XAxis 
                dataKey="hour" 
                stroke="#9ca3af"
                tick={{ fill: '#9ca3af', fontSize: 12 }}
                axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
              />
              <YAxis 
                stroke="#9ca3af"
                tick={{ fill: '#9ca3af', fontSize: 12 }}
                domain={[0, 100]}
                tickFormatter={(value) => `${value}%`}
                axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
              />
              <Tooltip content={<CustomTooltip />} />
              <Legend 
                wrapperStyle={{ paddingTop: '20px' }}
                formatter={(value) => <span style={{ color: '#9ca3af', fontSize: '12px' }}>{value}</span>}
              />
              {predictions.slice(0, 5).map((road, index) => {
                const colors = ['#00d4aa', '#6366f1', '#f59e0b', '#ef4444', '#10b981'];
                return (
                  <Area
                    key={road.road_id}
                    type="monotone"
                    dataKey={road.road_name}
                    stroke={colors[index % colors.length]}
                    fill={`url(#colorGradient)`}
                    strokeWidth={2}
                    dot={{ fill: colors[index % colors.length], strokeWidth: 2, r: 4 }}
                    activeDot={{ r: 6, strokeWidth: 0 }}
                  />
                );
              })}
            </ComposedChart>
          </ResponsiveContainer>
        ) : (
          <div className="chart-empty">
            <p>No prediction data available</p>
          </div>
        )}
      </div>

      <div className="chart-insights">
        <div className="insight-item">
          <div className="insight-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/>
            </svg>
          </div>
          <div className="insight-content">
            <span className="insight-title">Prediction Accuracy</span>
            <span className="insight-value">85%</span>
          </div>
        </div>
        <div className="insight-item">
          <div className="insight-icon warning">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10"/>
              <path d="M12 6v6l4 2"/>
            </svg>
          </div>
          <div className="insight-content">
            <span className="insight-title">Peak Expected</span>
            <span className="insight-value">+2 hours</span>
          </div>
        </div>
        <div className="insight-item">
          <div className="insight-icon danger">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
            </svg>
          </div>
          <div className="insight-content">
            <span className="insight-title">High Congestion</span>
            <span className="insight-value">2 Roads</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PredictionChart;
