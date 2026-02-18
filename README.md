# UrbanFlow AI - Intelligent Urban Traffic Prediction & Optimization System

An AI-driven traffic management system that predicts congestion 1-3 hours in advance, visualizes traffic patterns through geo-spatial heatmaps, and provides optimized route recommendations.

## Features

- **Traffic Prediction Dashboard**: Real-time visualization of traffic conditions
- **AI-based Congestion Prediction**: LSTM-based model predicting traffic 1-3 hours ahead
- **Geo-spatial Heatmap**: Interactive map with color-coded congestion levels
- **Route Optimization Engine**: A* algorithm with traffic-aware pathfinding
- **Weather Integration**: Weather impact analysis on traffic flow

## Tech Stack

### Backend
- **Python Flask**: RESTful API
- **MongoDB**: Database for traffic data storage
- **TensorFlow/Keras**: ML model for traffic prediction

### Frontend
- **React 18**: UI Framework with TypeScript
- **Leaflet**: Interactive maps
- **Recharts**: Data visualization
- **Axios**: HTTP client
- **Zustand**: State management

## Project Structure

```
TRAFFIC_PREDICTION_SYSTEM/
├── backend/
│   ├── app.py              # Flask application
│   ├── config.py           # Configuration
│   ├── data/
│   │   ├── data_generator.py  # Simulated traffic data
│   │   └── database.py        # MongoDB operations
│   ├── models/
│   │   ├── traffic_model.py   # LSTM prediction model
│   │   └── route_optimizer.py # A* route optimization
│   └── routes/
│       ├── traffic.py      # Traffic API endpoints
│       ├── route.py        # Route API endpoints
│       └── weather.py      # Weather API endpoints
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── services/      # API service
│   │   ├── types/         # TypeScript types
│   │   └── styles/        # CSS variables
│   └── package.json
├── requirements.txt
├── SPEC.md
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- MongoDB (local or Atlas)

### Backend Setup

1. Navigate to the backend directory:
```
bash
cd TRAFFIC_PREDICTION_SYSTEM
```

2. Create a virtual environment:
```
bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```
bash
pip install -r requirements.txt
```

4. Start MongoDB (or use MongoDB Atlas)

5. Run the backend server:
```
bash
cd backend
python app.py
```

The API will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```
bash
cd frontend
```

2. Install dependencies:
```
bash
npm install
```

3. Start the development server:
```
bash
npm start
```

The application will open at `http://localhost:3000`

## API Endpoints

### Traffic
- `GET /api/traffic/current` - Get current traffic data
- `GET /api/traffic/predicted` - Get predicted congestion
- `GET /api/traffic/metrics` - Get dashboard metrics

### Routes
- `POST /api/route/optimize` - Optimize route
- `POST /api/route/alternatives` - Get route alternatives

### Weather
- `GET /api/weather/current` - Get current weather
- `GET /api/weather/forecast` - Get weather forecast

## Demo Usage

1. Start both backend and frontend servers
2. Open the browser at `http://localhost:3000`
3. The dashboard will display:
   - Live traffic heatmap
   - Congestion predictions (next 3 hours)
   - Traffic metrics
   - Route optimizer

## Future Enhancements

- Real-time traffic camera integration
- Public transit API integration
- Emergency vehicle prioritization
- Machine learning model retraining pipeline
- Multi-city support
- Mobile app development

## License

MIT License
