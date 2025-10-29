"""
Load parcel data from shapefile/GeoJSON into database
"""
import argparse
import geopandas as gpd
from pathlib import Path
from sqlalchemy import select, text
from shapely import wkb

from db.session import SessionLocal
from db.models import Parcel


def load_parcels_from_file(
    file_path: str,
    limit: int = None,
    source_srid: int = 4326,
    target_srid: int = 2898,
    skip_existing: bool = True
) -> int:
    """
    Load parcels from shapefile or GeoJSON into database
    
    Args:
        file_path: Path to shapefile (.shp) or GeoJSON (.geojson, .json)
        limit: Maximum number of parcels to load (for testing)
        source_srid: Source coordinate system (default: 4326 = WGS84)
        target_srid: Target coordinate system (default: 2898 = Michigan State Plane South, feet)
        skip_existing: Skip parcels that already exist (based on parcel_id)
    
    Returns:
        Number of parcels loaded
    """
    print(f"📂 Loading parcels from: {file_path}")
    print(f"🗺️  Transforming from EPSG:{source_srid} → EPSG:{target_srid}")
    
    # Read the file with GeoPandas
    try:
        gdf = gpd.read_file(file_path)
        print(f"✅ Read {len(gdf)} parcels from file")
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        raise
    
    # Show available columns
    print(f"📋 Columns: {list(gdf.columns)}")
    
    # Transform to target CRS (Michigan State Plane South, feet)
    if gdf.crs is None:
        print(f"⚠️  No CRS found, assuming EPSG:{source_srid}")
        gdf = gdf.set_crs(epsg=source_srid)
    
    print(f"🔄 Transforming from {gdf.crs} to EPSG:{target_srid}...")
    gdf = gdf.to_crs(epsg=target_srid)
    
    # Apply limit if specified
    if limit:
        gdf = gdf.head(limit)
        print(f"📊 Limited to {len(gdf)} parcels for testing")
    
    # Connect to database
    db = SessionLocal()
    loaded_count = 0
    skipped_count = 0
    error_count = 0
    
    try:
        for idx, row in gdf.iterrows():
            try:
                # Extract parcel attributes (adjust field names based on your data)
                # Common field name variations in Detroit data:
                # - parcel_id: 'PARCELNO', 'PARCEL_ID', 'PIN', 'PARCEL_NUM'
                # - address: 'ADDRESS', 'SITE_ADDR', 'PROP_ADDR'
                # - zoning: 'ZONING', 'ZONE', 'ZONE_CODE'
                
                parcel_id = None
                for field in ['PARCELNO', 'PARCEL_ID', 'PIN', 'PARCEL_NUM', 'parcel_id']:
                    if field in row and row[field]:
                        parcel_id = str(row[field])
                        break
                
                if not parcel_id:
                    print(f"⚠️  Row {idx}: No parcel_id found, skipping")
                    error_count += 1
                    continue
                
                # Check if already exists
                if skip_existing:
                    existing = db.execute(
                        select(Parcel).where(Parcel.parcel_id == parcel_id)
                    ).scalar_one_or_none()
                    
                    if existing:
                        skipped_count += 1
                        if skipped_count % 100 == 0:
                            print(f"⏭️  Skipped {skipped_count} existing parcels...")
                        continue
                
                # Extract address
                address = None
                for field in ['ADDRESS', 'SITE_ADDR', 'PROP_ADDR', 'address']:
                    if field in row and row[field]:
                        address = str(row[field])
                        break
                
                # Extract zoning code
                zoning_code = None
                for field in ['ZONING', 'ZONE', 'ZONE_CODE', 'zoning_code', 'zoning_district']:
                    if field in row and row[field]:
                        zoning_code = str(row[field])
                        break
                
                # Extract zip code
                zip_code = None
                for field in ['ZIP', 'ZIP_CODE', 'ZIPCODE', 'zip_code']:
                    if field in row and row[field]:
                        zip_code = str(row[field])
                        break
                
                # Extract total floor area (building square footage)
                total_floor_area = None
                for field in ['total_floor_area', 'TOTAL_FLOOR_AREA', 'FLOOR_AREA', 'BLDG_AREA']:
                    if field in row and row[field]:
                        try:
                            total_floor_area = float(row[field])
                            if total_floor_area > 0:
                                break
                        except (ValueError, TypeError):
                            continue
                
                # Get geometry and compute area
                geom = row.geometry
                area_sqft = geom.area  # Already in square feet since we transformed to EPSG:2898
                
                # Compute centroid
                centroid = geom.centroid
                
                # Create parcel record
                parcel = Parcel(
                    parcel_id=parcel_id,
                    address=address,
                    city="Detroit",
                    state="MI",
                    zip_code=zip_code,
                    zoning_code=zoning_code,
                    area_sqft=area_sqft,
                    total_floor_area=total_floor_area,
                    data_source="Detroit Open Data"
                )
                
                db.add(parcel)
                db.flush()  # Get the ID
                
                # Set geometry using PostGIS (easier than SQLAlchemy for complex geometries)
                geom_wkb = wkb.dumps(geom, hex=True, srid=target_srid)
                centroid_wkb = wkb.dumps(centroid, hex=True, srid=target_srid)
                
                db.execute(text("""
                    UPDATE parcels 
                    SET geometry = :geom,
                        centroid = :centroid
                    WHERE id = :parcel_id
                """), {
                    "geom": geom_wkb,
                    "centroid": centroid_wkb,
                    "parcel_id": parcel.id
                })
                
                loaded_count += 1
                
                if loaded_count % 50 == 0:
                    db.commit()
                    print(f"✅ Loaded {loaded_count} parcels...")
                
            except Exception as e:
                print(f"❌ Error loading parcel {idx}: {e}")
                error_count += 1
                continue
        
        # Final commit
        db.commit()
        
        print(f"\n🎉 Successfully loaded {loaded_count} parcels")
        if skipped_count > 0:
            print(f"⏭️  Skipped {skipped_count} existing parcels")
        if error_count > 0:
            print(f"⚠️  {error_count} errors encountered")
        
        return loaded_count
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error during batch load: {e}")
        raise
    finally:
        db.close()


def main():
    """CLI for loading parcels"""
    parser = argparse.ArgumentParser(description="Load parcel data into database")
    parser.add_argument("file", help="Path to shapefile or GeoJSON")
    parser.add_argument("--limit", type=int, help="Limit number of parcels to load")
    parser.add_argument("--source-srid", type=int, default=4326, help="Source SRID (default: 4326)")
    parser.add_argument("--no-skip-existing", action="store_true", help="Don't skip existing parcels")
    
    args = parser.parse_args()
    
    load_parcels_from_file(
        file_path=args.file,
        limit=args.limit,
        source_srid=args.source_srid,
        skip_existing=not args.no_skip_existing
    )


if __name__ == "__main__":
    main()

