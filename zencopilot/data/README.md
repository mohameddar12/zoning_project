# Data Sources for Detroit

## Parcel Data

**Source:** Detroit Open Data Portal  
**Dataset:** Parcel Boundaries  
**URL:** https://data.detroitmi.gov/datasets/parcel-boundaries

### Download Options

1. **Direct Download (GeoJSON)**
   ```bash
   curl -o data/raw/detroit_parcels.geojson "https://opendata.arcgis.com/api/v3/datasets/75c6035c43a54a12bc7e3ee1f8fdb3a6_0/downloads/data?format=geojson&spatialRefId=4326"
   ```

2. **Direct Download (Shapefile)**
   ```bash
   curl -o data/raw/detroit_parcels.zip "https://opendata.arcgis.com/api/v3/datasets/75c6035c43a54a12bc7e3ee1f8fdb3a6_0/downloads/data?format=shp&spatialRefId=4326"
   unzip data/raw/detroit_parcels.zip -d data/raw/detroit_parcels/
   ```

3. **API Query (Small Sample)**
   ```bash
   # Get first 500 parcels as GeoJSON
   curl -o data/raw/detroit_parcels_sample.geojson "https://services2.arcgis.com/qvkbeam7Wirps6zC/arcgis/rest/services/Parcel_Boundaries/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson&resultRecordCount=500"
   ```

## Zoning District Boundaries

**Source:** Detroit Open Data Portal  
**Dataset:** Zoning Districts  
**URL:** https://data.detroitmi.gov/datasets/zoning

### Download
```bash
curl -o data/raw/detroit_zoning.geojson "https://opendata.arcgis.com/datasets/detroit-zoning.geojson"
```

## Directory Structure

```
data/
  seeds/          # CSV seed data (version controlled)
  raw/            # Downloaded shapefiles/GeoJSON (git ignored)
  processed/      # Cleaned/transformed data
  loaders/        # Python scripts to load data
```

## Loading Data

### Load Zoning Districts (from CSV)
```bash
python -m data.loaders.load_zones
```

### Load Parcels (from downloaded file)
```bash
# Load first 500 parcels for testing
python -m data.loaders.load_parcels data/raw/detroit_parcels_sample.geojson --limit 500

# Load all parcels from shapefile
python -m data.loaders.load_parcels data/raw/detroit_parcels/Parcel_Boundaries.shp
```

