# 🚀 Quick Start Guide

## Your Environment is Ready! ✅

Everything is already set up and running:

- ✅ PostgreSQL + PostGIS database running in Docker
- ✅ 10 zoning districts loaded (R1, R2, R3, R4, B2, B4, B6, M1, M2, SD1)
- ✅ 5 sample parcels loaded
- ✅ FastAPI server running at `http://localhost:8000`

---

## 🔍 Test the API

### 1. Root Endpoint

```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "message": "Welcome to Zoning Envelope Copilot API",
  "version": "0.1.0",
  "status": "running",
  "environment": "local"
}
```

### 2. Health Check

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "parcels": 5,
  "zones": 10
}
```

### 3. List All Zoning Districts

```bash
curl http://localhost:8000/zones
```

### 4. Calculate Building Envelope

**Available parcel IDs:**
- `02-22-280-001` - 123 Main St (R1 zoning)
- `02-22-280-002` - 234 Main St (R1 zoning)
- `18-05-155-010` - 456 Michigan Ave (R2 zoning) ✨ **Best for testing**
- `18-05-155-011` - 567 Michigan Ave (R2 zoning)
- `23-14-100-005` - 789 Woodward Ave (B4 zoning)

**Basic request:**
```bash
curl -X POST http://localhost:8000/envelope/calculate \
  -H "Content-Type: application/json" \
  -d '{"parcel_id": "18-05-155-010"}'
```

**With custom setbacks:**
```bash
curl -X POST http://localhost:8000/envelope/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "parcel_id": "18-05-155-010",
    "override_setbacks": {
      "front": 10,
      "rear": 15,
      "side": 5
    }
  }'
```

**With custom height:**
```bash
curl -X POST http://localhost:8000/envelope/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "parcel_id": "18-05-155-010",
    "override_max_height_ft": 50,
    "override_max_stories": 4
  }'
```

---

## 📊 Understanding the Response

The envelope calculation returns:

- **metrics** - Buildable area, floor area, FAR, lot coverage
- **setbacks_applied** - Front, rear, side, corner side setbacks
- **envelope_geometry** - GeoJSON polygon of buildable area
- **constraints** - List of zoning constraints applied
- **warnings** - Any issues or limitations

**Example response:**
```json
{
  "parcel_id": "18-05-155-010",
  "address": "456 Michigan Ave",
  "zoning_code": "R2",
  "zoning_name": "Two-Family Residential",
  "metrics": {
    "buildable_area_sqft": 241.92,
    "max_floor_area_sqft": 483.84,
    "max_height_ft": 35.0,
    "max_stories": 2,
    "achievable_stories": 2,
    "actual_far": 0.082,
    "lot_coverage_pct": 4.09,
    "parcel_area_sqft": 5912.08
  },
  "setbacks_applied": {
    "front": 20.0,
    "rear": 25.0,
    "side": 5.0,
    "corner_side": 15.0
  },
  "envelope_geometry": { ... },
  "constraints": [ ... ],
  "warnings": []
}
```

---

## 🌐 Interactive API Documentation

Visit these URLs in your browser:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

You can test all endpoints interactively from the Swagger UI!

---

## 🔧 Common Commands

**Stop the API server:**
```bash
# Find the process
ps aux | grep uvicorn

# Kill it (or just Ctrl+C if running in terminal)
kill <PID>
```

**Restart the database:**
```bash
cd infra
docker-compose restart
```

**View database logs:**
```bash
cd infra
docker-compose logs -f postgres
```

**Connect to database:**
```bash
docker exec -it zencopilot_db psql -U zencopilot -d zencopilot
```

**Reload data:**
```bash
# From zencopilot directory
python -m data.loaders.load_zones
python -m data.loaders.load_parcels data/raw/detroit_parcels_sample.geojson
```

---

## 🎯 Next Steps

1. **Explore the API** - Try different parcels and parameters
2. **Add more data** - Load additional parcels from Detroit Open Data
3. **Customize rules** - Modify zoning districts in the database
4. **Build a client** - Create a SketchUp plugin or web UI
5. **Extend functionality** - Add more envelope calculation features

---

## 💡 Tips

- Use parcel `18-05-155-010` for testing - it has good buildable area
- Parcel `02-22-280-001` will show warnings (setbacks too large for lot)
- All measurements are in **feet** (EPSG:2898 - Michigan State Plane South)
- API automatically caches envelope calculations in the database
- Override setbacks or height to test "what-if" scenarios

---

## 🆘 Troubleshooting

**Database connection errors:**
```bash
# Check if database is running
docker ps | grep zencopilot_db

# Restart database
cd infra && docker-compose restart
```

**Import errors:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

**Port 8000 already in use:**
```bash
# Use a different port
uvicorn api.main:app --reload --port 8001
```

**Can't find parcels:**
```bash
# Reload sample data
python -m data.loaders.load_parcels data/raw/detroit_parcels_sample.geojson
```

---

Happy coding! 🎉

