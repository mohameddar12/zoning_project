# 🗺️ How to Get Real Detroit Parcel Data

## Quick Start - Download Real Data

### **Option 1: Detroit Open Data Portal** ⭐ RECOMMENDED

**URL:** https://data.detroitmi.gov/

**Steps:**
1. Visit https://data.detroitmi.gov/
2. Search for "parcels" or "property"
3. Look for datasets like:
   - "Parcels"
   - "Property Information"
   - "Tax Parcels"
4. Download as **GeoJSON** (preferred) or **Shapefile**
5. Save to your computer

**Expected fields:**
- `PARCELNO` or `PARCEL_ID` - Parcel identifier
- `ADDRESS` - Street address
- `ZONING` - Zoning code
- `geometry` - Parcel boundary polygon

---

### **Option 2: Detroit GIS / ArcGIS Portal**

**URL:** https://detroitmi.maps.arcgis.com/

**Steps:**
1. Visit the ArcGIS portal
2. Search for "parcels"
3. Find the parcels layer
4. Export as GeoJSON or Shapefile

---

### **Option 3: Michigan Open Data**

**URL:** https://gis-michigan.opendata.arcgis.com/

Search for Detroit parcels in the state database.

---

### **Option 4: Direct Download (if available)**

Some common Detroit data URLs:
```
https://data.detroitmi.gov/api/geospatial/[dataset-id]?method=export&format=GeoJSON
```

---

## After You Download

### **Step 1: Check the File**

Put the downloaded file somewhere accessible, like:
```
~/Downloads/detroit_parcels.geojson
```

Verify it's a valid file:
```bash
file ~/Downloads/detroit_parcels.geojson
# Should show: "JSON data" or similar
```

Check how many parcels:
```bash
cat ~/Downloads/detroit_parcels.geojson | grep -o '"type": "Feature"' | wc -l
# Should show a large number (thousands)
```

---

### **Step 2: Load Into Database**

```bash
cd /Users/mohameddarwiche/zoning_project/zencopilot
source ../venv/bin/activate

# Load first 500 parcels
python -m data.loaders.load_parcels ~/Downloads/detroit_parcels.geojson --limit 500

# Or load more
python -m data.loaders.load_parcels ~/Downloads/detroit_parcels.geojson --limit 1000
```

**What this does:**
- Reads the GeoJSON file
- Transforms coordinates to Michigan State Plane (EPSG:2898)
- Calculates accurate parcel areas in sq ft
- Loads into your database

---

### **Step 3: Verify Loaded Data**

Check what you loaded:
```bash
curl http://localhost:8000/health
# Should show increased parcel count
```

Test with a real parcel:
```bash
# Pick a parcel ID from the file and test
curl -X POST http://localhost:8000/envelope/calculate \
  -H "Content-Type: application/json" \
  -d '{"parcel_id":"REAL_PARCEL_ID_HERE"}'
```

---

## Troubleshooting

### **Can't Find Detroit Data?**

Try these alternative searches:
- "Detroit property data"
- "Wayne County parcels"
- "Detroit assessor data"
- "Detroit GIS parcels"

### **Field Names Don't Match?**

The loader script looks for these common field names:
- Parcel ID: `PARCELNO`, `PARCEL_ID`, `PIN`, `PARCEL_NUM`
- Address: `ADDRESS`, `SITE_ADDR`, `PROP_ADDR`
- Zoning: `ZONING`, `ZONE`, `ZONE_CODE`

If your data uses different names, we can adjust the loader.

### **Wrong Coordinate System?**

The loader handles this automatically:
- Input: Usually WGS84 (EPSG:4326) - latitude/longitude
- Output: Michigan State Plane South (EPSG:2898) - feet
- Automatic transformation using GeoPandas

---

## What You'll Get

After loading real data:
- ✅ Accurate parcel boundaries
- ✅ Correct square footage calculations
- ✅ Real addresses
- ✅ Actual parcel IDs
- ✅ Production-ready reports

---

## Alternative: Start Small

If you can't find a full dataset, you can:

1. **Get a few real parcels** from city records
2. **Create a GeoJSON manually** with real coordinates
3. **Load those first** to test with real data
4. **Expand later** as you get more data

---

## Need Help?

If you can't find the data after trying these sources:

1. Call Detroit Planning Department: (313) 224-3490
2. Ask for GIS/parcel data availability
3. They can point you to the right download location

---

**Ready to load once you download!**

