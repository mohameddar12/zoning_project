# 🏗️ Zoning Envelope Copilot — Local Dev Setup

This guide walks you through setting up the full local environment for the **Detroit MVP** of Zoning Envelope Copilot.

---

## 📦 1. Prerequisites

Install the following first:

| Tool | Version | Notes |
|------|----------|-------|
| Python | ≥3.11 | for FastAPI + geo libs |
| PostgreSQL | ≥15 | |
| PostGIS | ≥3.3 | enables spatial queries |
| Git | latest | |
| Node (optional) | ≥20 | if you plan to build a web UI |
| Docker + Compose | latest | optional but recommended |

---

## 🧭 2. Directory Layout

```bash
zencopilot/
  api/
    main.py
    routers/
    schemas/
  core/
  data/
  db/
  services/
  infra/
  tests/
  SETUP.md
```

---

## 🚀 3. Getting Started

### Step 1: Create Virtual Environment

```bash
cd zoning_project
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
cd zencopilot
pip install -r requirements.txt
```

### Step 3: Start PostgreSQL + PostGIS

Using Docker (recommended):

```bash
cd infra
docker-compose up -d
```

Or install PostgreSQL 15+ and PostGIS 3.3+ locally and create a database named `zencopilot`.

### Step 4: Configure Environment Variables

Create a `.env` file in the `zencopilot` directory:

```bash
# Database Configuration
DATABASE_URL=postgresql://zencopilot:zencopilot@localhost:5432/zencopilot
DB_HOST=localhost
DB_PORT=5432
DB_NAME=zencopilot
DB_USER=zencopilot
DB_PASSWORD=zencopilot

# Application Configuration
ENV=local
PORT=8000
DEBUG=true
API_HOST=0.0.0.0

# PostGIS Configuration
POSTGIS_SRID=2898
```

### Step 5: Load Sample Data

Load zoning districts:

```bash
python -m data.loaders.load_zones
```

Load sample parcels:

```bash
python -m data.loaders.load_parcels data/raw/detroit_parcels_sample.geojson --limit 10
```

### Step 6: Start Development Server

```bash
uvicorn api.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

---

## 📝 4. Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://zencopilot:zencopilot@localhost:5432/zencopilot` |
| `DB_HOST` | Database host | `localhost` |
| `DB_PORT` | Database port | `5432` |
| `DB_NAME` | Database name | `zencopilot` |
| `DB_USER` | Database user | `zencopilot` |
| `DB_PASSWORD` | Database password | `zencopilot` |
| `ENV` | Environment (local, dev, prod) | `local` |
| `PORT` | API server port | `8000` |
| `DEBUG` | Enable debug logging | `true` |
| `POSTGIS_SRID` | Spatial reference system ID | `2898` (Michigan State Plane South, feet) |

---

## 🗄️ 5. Database Setup

The database schema includes three main tables:

1. **parcels** - Land parcels with geometry
2. **zoning_districts** - Zoning regulations and rules
3. **envelope_analyses** - Cached envelope calculations

Tables are automatically created on first startup via SQLAlchemy.

### Loading Additional Data

**Load parcels from shapefile or GeoJSON:**

```bash
python -m data.loaders.load_parcels path/to/parcels.geojson
```

**Load zoning districts from CSV:**

```bash
python -m data.loaders.load_zones
```

### Database Schema

See `db/models.py` for complete schema definitions.

---

## 🧪 6. Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=zencopilot tests/

# Run specific test file
pytest tests/test_geometry.py
```

---

## 📚 7. API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

