# 🗺️ Getting Detroit Street Data - Step by Step

## Option 1: OpenStreetMap via Geofabrik (RECOMMENDED)

### Download
```bash
cd /Users/mohameddarwiche/zoning_project/zencopilot/data/raw
curl -O https://download.geofabrik.de/north-america/us/michigan-latest-free.shp.zip
unzip michigan-latest-free.shp.zip
```

### What You'll Get
- `gis_osm_roads_free_1.shp` - All roads (highways, streets, residential)
- Already in WGS84 (EPSG:4326) - will need to transform to EPSG:2898

### File Size
~150-200 MB (all of Michigan)

---

## Option 2: Census TIGER/Line (Official US Government Data)

### Download Wayne County Roads
```bash
cd /Users/mohameddarwiche/zoning_project/zencopilot/data/raw
curl -O https://www2.census.gov/geo/tiger/TIGER2024/ROADS/tl_2024_26163_roads.zip
unzip tl_2024_26163_roads.zip
```

### What You'll Get
- `tl_2024_26163_roads.shp` - All Wayne County roads (includes Detroit)
- In NAD83 (EPSG:4269) - will need to transform to EPSG:2898
- Attributes: FULLNAME (street name), RTTYP (road type), MTFCC (road class)

### File Size
~50-80 MB (Wayne County only)

---

## Option 3: OpenStreetMap via Overpass API (Detroit Only)

### Using Overpass Turbo (Web Interface)
1. Go to: https://overpass-turbo.eu/
2. Paste this query:
```
[out:json][timeout:90];
// Get Detroit city boundary
area["name"="Detroit"]["admin_level"="8"]->.detroit;

// Get all roads in Detroit
(
  way["highway"]["highway"!~"footway|path|steps|cycleway"](area.detroit);
);

// Output as geometry
out geom;
```
3. Click "Run"
4. Click "Export" → "GeoJSON"
5. Save as `detroit_roads_osm.geojson`

### Using Command Line (curl)
```bash
cd /Users/mohameddarwiche/zoning_project/zencopilot/data/raw

# Create query file
cat > overpass_query.txt << 'EOF'
[out:json][timeout:120];
area["name"="Detroit"]["admin_level"="8"]->.detroit;
(
  way["highway"]["highway"!~"footway|path|steps|cycleway"](area.detroit);
);
out geom;
EOF

# Query Overpass API
curl -X POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d @overpass_query.txt \
  "https://overpass-api.de/api/interpreter" \
  -o detroit_roads_osm.geojson
```

---

## Option 4: Michigan Geographic Data Library

### Website
https://gis-michigan.opendata.arcgis.com/

### Search for:
- "roads"
- "transportation"
- "centerlines"

### Look for datasets like:
- "Michigan Roads"
- "Wayne County Roads"
- "MDOT Roads"

---

## After Download: Transform to EPSG:2898

All street data needs to be in **EPSG:2898** (Michigan State Plane South, feet) to match your parcels.

### Check current CRS
```bash
ogrinfo -al -so your_streets.shp | grep "PROJCS\|GEOGCS"
```

### Transform to EPSG:2898
```bash
ogr2ogr -t_srs EPSG:2898 detroit_streets_2898.shp original_streets.shp
```

Or using Python (GeoPandas):
```python
import geopandas as gpd

gdf = gpd.read_file('original_streets.shp')
gdf_transformed = gdf.to_crs(epsg=2898)
gdf_transformed.to_file('detroit_streets_2898.shp')
```

---

## Quick Verification

After downloading and transforming, verify the data:

```python
import geopandas as gpd

streets = gpd.read_file('detroit_streets_2898.shp')
print(f"Number of street segments: {len(streets)}")
print(f"CRS: {streets.crs}")
print(f"Bounds: {streets.total_bounds}")
print(f"Columns: {streets.columns.tolist()}")
print(f"\nFirst few streets:")
print(streets.head())
```

Expected results for Detroit:
- ~20,000-40,000 street segments
- CRS: EPSG:2898
- Bounds: roughly X: 13,100,000-13,150,000, Y: 250,000-290,000

---

## Troubleshooting

### "ogr2ogr command not found"
Install GDAL:
```bash
# macOS
brew install gdal

# Or use Python only (see GeoPandas method above)
```

### "File is too large"
Filter to Detroit only before loading:
```bash
# Clip to bounding box (approximate Detroit)
ogr2ogr -clipdst -83.3 42.25 -82.9 42.5 detroit_only.shp michigan_roads.shp
```

### "Wrong coordinate system"
Always verify EPSG:2898 after transformation:
```bash
ogrinfo -al -so detroit_streets_2898.shp | grep -A5 "Layer SRS WKT"
```

---

## 🎯 Recommended Approach

**For MVP / Quick Start:**
1. Download TIGER/Line (Option 2) - most reliable, official
2. Transform to EPSG:2898
3. Load into database

**For Production:**
1. Download OSM via Geofabrik (Option 1) - best coverage
2. Filter to Detroit boundary if needed
3. Transform to EPSG:2898
4. Load into database

**File to create next:**
`data/loaders/load_streets.py` (Phase 3)

