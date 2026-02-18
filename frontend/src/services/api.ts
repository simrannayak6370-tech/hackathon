/**
 * API Service for UrbanFlow AI
 * Handles all communication with the backend API
 */

import axios, { AxiosInstance } from 'axios';
import type {
  TrafficData,
  RoadPrediction,
  HeatmapData,
  TrafficMetrics,
  RouteRequest,
  RouteResponse,
  WeatherData,
  WeatherForecast,
  WeatherAlert,
  WeatherImpact,
  TrafficEvent,
  ApiResponse
} from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => {
        console.error('Request Error:', error);
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => {
        return response;
      },
      (error) => {
        console.error('API Error:', error.response?.data || error.message);
        return Promise.reject(error);
      }
    );
  }

  // ==================== Traffic API ====================

  async getCurrentTraffic(): Promise<ApiResponse<TrafficData[]>> {
    const response = await this.client.get('/traffic/current');
    return response.data;
  }

  async getPredictedTraffic(hours: number = 3, roadId?: string): Promise<ApiResponse<RoadPrediction[]>> {
    const params = new URLSearchParams();
    params.append('hours', hours.toString());
    if (roadId) {
      params.append('road_id', roadId);
    }
    const response = await this.client.get(`/traffic/predicted?${params}`);
    return response.data;
  }

  async getTrafficHistory(hours: number = 24, roadId?: string): Promise<ApiResponse<any>> {
    const params = new URLSearchParams();
    params.append('hours', hours.toString());
    if (roadId) {
      params.append('road_id', roadId);
    }
    const response = await this.client.get(`/traffic/history?${params}`);
    return response.data;
  }

  async getRoadTraffic(roadId: string): Promise<ApiResponse<any>> {
    const response = await this.client.get(`/traffic/road/${roadId}`);
    return response.data;
  }

  async getTrafficHeatmap(): Promise<ApiResponse<HeatmapData[]>> {
    const response = await this.client.get('/traffic/heatmap');
    return response.data;
  }

  async getTrafficMetrics(): Promise<ApiResponse<TrafficMetrics>> {
    const response = await this.client.get('/traffic/metrics');
    return response.data;
  }

  // ==================== Route API ====================

  async optimizeRoute(request: RouteRequest): Promise<ApiResponse<RouteResponse>> {
    const response = await this.client.post('/route/optimize', request);
    return response.data;
  }

  async getRouteAlternatives(request: RouteRequest): Promise<ApiResponse<RouteResponse>> {
    const response = await this.client.post('/route/alternatives', request);
    return response.data;
  }

  async getRouteHistory(limit: number = 10): Promise<ApiResponse<any>> {
    const response = await this.client.get(`/route/history?limit=${limit}`);
    return response.data;
  }

  async compareRoutes(request: RouteRequest): Promise<ApiResponse<any>> {
    const response = await this.client.post('/route/compare', request);
    return response.data;
  }

  // ==================== Weather API ====================

  async getCurrentWeather(): Promise<ApiResponse<WeatherData>> {
    const response = await this.client.get('/weather/current');
    return response.data;
  }

  async getWeatherForecast(hours: number = 24): Promise<ApiResponse<WeatherForecast[]>> {
    const response = await this.client.get(`/weather/forecast?hours=${hours}`);
    return response.data;
  }

  async getWeatherImpact(): Promise<ApiResponse<WeatherImpact>> {
    const response = await this.client.get('/weather/impact');
    return response.data;
  }

  async getWeatherAlerts(): Promise<ApiResponse<WeatherAlert[]>> {
    const response = await this.client.get('/weather/alerts');
    return response.data;
  }

  // ==================== Events API ====================

  async getEvents(): Promise<ApiResponse<TrafficEvent[]>> {
    const response = await this.client.get('/events');
    return response.data;
  }

  // ==================== Health Check ====================

  async healthCheck(): Promise<ApiResponse<{ status: string; service: string; version: string }>> {
    const response = await this.client.get('/health');
    return response.data;
  }
}

// Export singleton instance
export const apiService = new ApiService();

// Export individual API methods for convenience
export const {
  getCurrentTraffic,
  getPredictedTraffic,
  getTrafficHistory,
  getRoadTraffic,
  getTrafficHeatmap,
  getTrafficMetrics,
  optimizeRoute,
  getRouteAlternatives,
  getRouteHistory,
  compareRoutes,
  getCurrentWeather,
  getWeatherForecast,
  getWeatherImpact,
  getWeatherAlerts,
  getEvents,
  healthCheck,
} = apiService;

export default apiService;
