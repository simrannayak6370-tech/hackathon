from backend.app import create_app
import json

app = create_app()
client = app.test_client()

print("=" * 60)
print("Testing API Endpoints")
print("=" * 60)

# Test health endpoint
print("\n1. Testing GET /api/health")
response = client.get('/api/health')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    print(f"   Response: {response.get_json()}")
else:
    print(f"   Error: {response.get_json()}")

# Test cities endpoint
print("\n2. Testing GET /api/traffic/cities")
response = client.get('/api/traffic/cities')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"   Success! Cities count: {data.get('count')}")
else:
    print(f"   Error: {response.get_json()}")

# Test current traffic endpoint
print("\n3. Testing GET /api/traffic/current")
response = client.get('/api/traffic/current')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"   Success! City: {data.get('city')}, Roads: {data.get('count')}")
else:
    print(f"   Error: {response.get_json()}")

# Test current traffic with city parameter
print("\n4. Testing GET /api/traffic/current?city=Bhubaneswar")
response = client.get('/api/traffic/current?city=Bhubaneswar')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"   Success! City: {data.get('city')}, Roads: {data.get('count')}")
else:
    print(f"   Error: {response.get_json()}")

# Test predicted traffic
print("\n5. Testing GET /api/traffic/predicted")
response = client.get('/api/traffic/predicted?hours=3')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"   Success! Predictions count: {data.get('count')}")
else:
    print(f"   Error: {response.get_json()}")

# Test traffic history
print("\n6. Testing GET /api/traffic/history")
response = client.get('/api/traffic/history?hours=24')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"   Success! History count: {data.get('count')}")
else:
    print(f"   Error: {response.get_json()}")

# Test traffic heatmap
print("\n7. Testing GET /api/traffic/heatmap")
response = client.get('/api/traffic/heatmap')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"   Success! Heatmap points: {data.get('count')}")
else:
    print(f"   Error: {response.get_json()}")

# Test traffic metrics
print("\n8. Testing GET /api/traffic/metrics")
response = client.get('/api/traffic/metrics')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"   Success! Metrics: {data.get('data', {}).get('status')}")
else:
    print(f"   Error: {response.get_json()}")

# Test weather current
print("\n9. Testing GET /api/weather/current")
response = client.get('/api/weather/current')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"   Success! Weather: {data.get('data', {}).get('condition')}")
else:
    print(f"   Error: {response.get_json()}")

# Test weather forecast
print("\n10. Testing GET /api/weather/forecast")
response = client.get('/api/weather/forecast?hours=24')
print(f"    Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"    Success! Forecast hours: {data.get('forecast_hours')}")
else:
    print(f"    Error: {response.get_json()}")

# Test weather impact
print("\n11. Testing GET /api/weather/impact")
response = client.get('/api/weather/impact')
print(f"    Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"    Success! Impact: {data.get('impact', {}).get('description')}")
else:
    print(f"    Error: {response.get_json()}")

# Test weather alerts
print("\n12. Testing GET /api/weather/alerts")
response = client.get('/api/weather/alerts')
print(f"    Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"    Success! Alerts count: {data.get('count')}")
else:
    print(f"    Error: {response.get_json()}")

# Test events
print("\n13. Testing GET /api/events")
response = client.get('/api/events')
print(f"    Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"    Success! Events count: {data.get('count')}")
else:
    print(f"    Error: {response.get_json()}")

# Test route optimize
print("\n14. Testing POST /api/route/optimize")
response = client.post('/api/route/optimize', json={
    "origin": {"lat": 40.7128, "lng": -74.0060},
    "destination": {"lat": 40.7580, "lng": -73.9855},
    "optimization": "fastest"
})
print(f"    Status: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    print(f"    Success! Routes: {data.get('count')}")
else:
    print(f"    Error: {response.get_json()}")

print("\n" + "=" * 60)
print("All endpoint tests completed!")
print("=" * 60)
