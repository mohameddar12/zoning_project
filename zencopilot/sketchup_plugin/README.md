# Zoning Envelope Copilot - SketchUp Plugin

**Import real Detroit zoning envelopes directly into SketchUp for architectural design and massing studies.**

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![SketchUp](https://img.shields.io/badge/SketchUp-2017%2B-red)
![Platform](https://img.shields.io/badge/platform-Mac%20%7C%20Windows-lightgrey)

---

## 🎯 What It Does

This plugin connects SketchUp to the Zoning Copilot API, allowing you to:

1. **Enter a parcel ID** for any Detroit property
2. **Automatically fetch** zoning regulations and buildable envelope
3. **Import 3D geometry** showing the maximum buildable volume
4. **Design within constraints** using accurate zoning data

Perfect for:
- **Architects** doing site analysis
- **Developers** evaluating properties
- **Urban planners** studying massing
- **Real estate professionals** visualizing potential

---

## ✨ Features

### Real Data
- 400+ Detroit parcels with actual geometry
- 8 zoning districts (residential, commercial, high-rise)
- Authentic setback, FAR, and height calculations

### 3D Visualization
- Instant 3D buildable envelope geometry
- Color-coded by zoning type
- Accurate dimensions in feet/inches

### Rich Metadata
Each imported envelope includes:
- Parcel ID and address
- Zoning code and name
- Lot size and buildable area
- Maximum height and stories
- All setback requirements

### Easy to Use
- Simple menu integration
- One-click import process
- No manual calculations needed

---

## 📦 Installation

See [INSTALLATION.md](INSTALLATION.md) for detailed setup instructions.

**Quick Install:**
1. Copy plugin files to SketchUp Plugins folder
2. Restart SketchUp
3. Start Zoning Copilot API
4. Go to Plugins > Zoning Copilot > Import Envelope

---

## 🚀 Quick Start

### 1. Start the API

```bash
cd /path/to/zoning_project
source venv/bin/activate
cd zencopilot
uvicorn api.main:app --reload --port 8000
```

### 2. Import an Envelope

1. **Open SketchUp**
2. **Plugins** → **Zoning Copilot** → **Import Zoning Envelope...**
3. **Enter parcel ID:** `02000184.`
4. **Click OK**

A 3D envelope appears! 🎉

---

## 📊 Example Parcels

Try these parcels to see different zoning types:

### Downtown High-Rise (Zone 420)
```
Parcel ID: 02000184.
Address: 712 Cass Ave, Detroit, MI
Lot: 9,064 sqft | Height: 300 ft | Stories: 25
```

### Low-Density Residential (Zone 120)
```
Parcel ID: 18007150.
Address: 1573 Livernois, Detroit, MI
Lot: 4,060 sqft | Height: 35 ft | Stories: 2.5
```

### General Commercial (Zone 340)
```
Parcel ID: 16000253-7
Address: 5803 W Fort, Detroit, MI
Lot: 5,494 sqft | Height: 60 ft | No setbacks
```

---

## 🎨 Color Coding

Envelopes are automatically color-coded:

- **🔵 Light Blue:** Residential zones (100-200 series)
- **🟠 Orange:** Commercial zones (300 series)
- **🟣 Purple:** High-rise zones (400 series)

---

## 🛠️ Technical Details

### How It Works

1. **User enters** parcel ID in SketchUp dialog
2. **Plugin makes** HTTP POST to `/envelope/calculate` endpoint
3. **API calculates** buildable envelope based on:
   - Lot geometry
   - Zoning setbacks
   - FAR limits
   - Height restrictions
4. **Plugin converts** GeoJSON coordinates to SketchUp points
5. **Creates 3D geometry** by:
   - Drawing footprint polygon
   - Extruding to maximum height
   - Applying material and metadata

### Coordinate System

- **Input:** Michigan State Plane South (EPSG:2898, feet)
- **Output:** SketchUp units (inches)
- **Transformation:** Translated to origin for easy manipulation

### API Communication

```ruby
# Example API call
POST http://localhost:8000/envelope/calculate
Content-Type: application/json

{
  "parcel_id": "02000184."
}

# Response includes:
# - envelope_geometry (GeoJSON)
# - metrics (buildable area, height, FAR, etc.)
# - setbacks applied
# - warnings/constraints
```

---

## 📐 Using the Imported Envelope

Once imported, you can:

### Design Tools
- Use as a **massing guide** for your design
- **Measure** dimensions with SketchUp tape measure
- Create **architectural designs** within the envelope
- **Modify** the envelope (but it will lose accuracy)

### Analysis
- Run **shadow studies** to see sun impact
- Check **sight lines** from different angles
- Export to **other formats** (DWG, IFC, etc.)
- Generate **renderings** with the envelope

### Metadata
View envelope data:
1. Select the envelope group
2. **Window** → **Entity Info**
3. Click **Attributes** to see all zoning data

---

## 🔧 Configuration

### Change API URL

If your API runs on a different port:

1. **Plugins** → **Zoning Copilot** → **Settings**
2. Enter new URL (e.g., `http://localhost:3000`)
3. Click OK

---

## ⚠️ Limitations

### Current Version
- **Detroit parcels only** (400 properties in database)
- **Simplified setbacks** (uses uniform buffer, not directional)
- **No terrain** (assumes flat site)
- **Single building** (doesn't split into multiple structures)

### Small Parcels
Some residential parcels may show "No buildable area" because setbacks consume the entire lot. This is accurate - these lots can't support new construction under current zoning.

**Try commercial parcels** (zones 340, 420) which have minimal setbacks.

---

## 🐛 Troubleshooting

### Plugin not appearing?
- Check files are in correct Plugins folder
- Open Ruby Console (Window → Ruby Console) for errors
- Restart SketchUp completely

### "Failed to fetch envelope data"?
- Verify API is running: `curl http://localhost:8000/health`
- Check Settings has correct URL
- Look at API terminal for error messages

### Geometry looks wrong?
- Verify parcel ID is correct
- Check API response in browser
- Some parcels have complex geometry that may not import perfectly

---

## 🔮 Future Enhancements

Planned features for future versions:

- [ ] Address search (in addition to parcel ID)
- [ ] Multiple parcels at once
- [ ] Terrain integration
- [ ] Directional setback support
- [ ] Building program distribution
- [ ] Zoning variance scenarios
- [ ] PDF export from SketchUp
- [ ] More cities beyond Detroit

---

## 📝 License

This plugin is part of the Zoning Copilot project.

**Commercial Use:** Contact for licensing

**Development Use:** Free for testing and evaluation

---

## 🤝 Support

### Documentation
- [Installation Guide](INSTALLATION.md)
- API Documentation: http://localhost:8000/docs

### Getting Help
- Check API health: http://localhost:8000/health
- View API logs for errors
- Verify database has parcel data

---

## 🏗️ Architecture

```
┌─────────────┐
│  SketchUp   │
│   Plugin    │
│   (Ruby)    │
└──────┬──────┘
       │ HTTP POST
       │
       ▼
┌─────────────┐
│  FastAPI    │
│  localhost  │
│   :8000     │
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌─────────────┐
│ PostgreSQL  │────▶│   Detroit   │
│  + PostGIS  │     │Parcel Data  │
└─────────────┘     └─────────────┘
```

---

## 📊 Stats

- **400** Detroit parcels in database
- **8** zoning districts configured
- **29,124** zoning boundaries loaded
- **1-2 seconds** average import time

---

## 🎓 Learn More

- [Main Project README](../../README.md)
- [API Documentation](../API.md)
- [PDF Report Generator](../PDF_REPORT_README.md)

---

**Built with ❤️ for architects, developers, and urban planners**

© 2025 Zoning Copilot

