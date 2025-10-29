# Zoning Copilot

A comprehensive zoning analysis and building envelope tool for Detroit, providing automated zoning reports, 3D building envelope analysis, and integration with SketchUp.

## Features

- 🏢 **Automated Zoning Reports**: Generate detailed PDF reports for any parcel in Detroit
- 📐 **Building Envelope Analysis**: Calculate maximum buildable volume based on zoning regulations
- 🗺️ **Interactive Web Interface**: Search parcels and visualize zoning data
- 🔌 **SketchUp Plugin**: Import zoning data directly into your 3D models
- 🗄️ **Comprehensive Database**: Detroit parcels, zoning districts, and street data
- 📄 **PDF Generation**: Professional zoning reports with setbacks, height limits, and FAR calculations

## Project Structure

```
zoning_project/
├── zencopilot/           # Main application
│   ├── api/             # FastAPI REST endpoints
│   ├── core/            # Core geometry and metrics calculations
│   ├── data/            # Data loaders and raw GIS data
│   ├── db/              # Database models and migrations
│   ├── frontend/        # Web UI
│   ├── services/        # PDF generation and other services
│   └── sketchup_plugin/ # SketchUp integration
└── zoning_old_project/  # Previous iteration (reference)
```

## Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL with PostGIS extension
- Docker (optional, for database)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/zoning_project.git
   cd zoning_project
   ```

2. **Set up virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r zencopilot/requirements.txt
   ```

4. **Start the database**
   ```bash
   cd zencopilot/infra
   docker-compose up -d
   ```

5. **Load the data**
   ```bash
   cd zencopilot
   python data/loaders/load_zones.py
   python data/loaders/load_parcels.py
   python data/loaders/load_streets.py
   ```

6. **Run the API server**
   ```bash
   cd zencopilot
   uvicorn api.main:app --reload
   ```

The API will be available at `http://localhost:8000`

### Web Interface

Open `zencopilot/frontend/index.html` in a web browser to access the interactive map and parcel search.

## Usage

### Generate a Zoning Report

```python
import requests

# Get report for a specific parcel
parcel_id = "18_05_155_010"
response = requests.get(f"http://localhost:8000/reports/{parcel_id}")

# Save PDF
with open("zoning_report.pdf", "wb") as f:
    f.write(response.content)
```

### API Endpoints

- `GET /reports/{parcel_id}` - Generate PDF zoning report
- `GET /reports/{parcel_id}/json` - Get zoning data as JSON
- `POST /envelopes/calculate` - Calculate building envelope for custom parameters
- `GET /parcels/search?address={address}` - Search parcels by address

## SketchUp Plugin

See [SketchUp Plugin Documentation](zencopilot/sketchup_plugin/README.md) for installation and usage instructions.

## Documentation

- [Setup Guide](zencopilot/SETUP.md)
- [Quick Start](zencopilot/QUICKSTART.md)
- [PDF Report Documentation](zencopilot/PDF_REPORT_README.md)
- [Project Status](zencopilot/PROJECT_STATUS.md)

## Technology Stack

- **Backend**: Python, FastAPI, SQLAlchemy
- **Database**: PostgreSQL with PostGIS
- **GIS Processing**: GeoPandas, Shapely, Fiona
- **PDF Generation**: WeasyPrint
- **Frontend**: Vanilla JavaScript with Leaflet.js
- **3D Integration**: SketchUp Ruby API

## Data Sources

- Detroit Open Data Portal (parcels, zoning districts)
- OpenStreetMap (street centerlines and infrastructure)
- Detroit Zoning Ordinance (regulations and requirements)

## Development

### Running Tests

```bash
cd zencopilot
pytest tests/
```

### Code Quality

```bash
# Format code
black .

# Lint
flake8 .
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

[Add your license here]

## Contact

[Add your contact information]

## Acknowledgments

- City of Detroit for open data
- OpenStreetMap contributors

