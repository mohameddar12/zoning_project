import geopandas as gpd
from sqlalchemy import text
from db import get_db
import sys

# Detroit bounding box (from our query, with small buffer)
DETROIT_BOUNDS = {
    'min_lon': -83.13,   # Added ~0.01° buffer (~1km)
    'max_lon': -83.04,
    'min_lat': 42.30,
    'max_lat': 42.40
}

def filter_to_detroit(streets_gdf):
    """
    Filter streets to Detroit bounding box.
    
    Args:
        streets_gdf: GeoDataFrame with all Michigan streets
    
    Returns:
        GeoDataFrame with only Detroit-area streets
    """
    print(f"Filtering {len(streets_gdf):,} streets to Detroit bounding box...")
    
    # Use GeoPandas spatial filtering
    detroit_streets = streets_gdf.cx[
        DETROIT_BOUNDS['min_lon']:DETROIT_BOUNDS['max_lon'],
        DETROIT_BOUNDS['min_lat']:DETROIT_BOUNDS['max_lat']
    ]
    
    print(f"✅ Filtered to {len(detroit_streets):,} streets in Detroit area")
    return detroit_streets