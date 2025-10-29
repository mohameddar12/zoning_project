"""
Assign zoning codes to parcels by spatial intersection
"""
import geopandas as gpd
from shapely import wkb
from sqlalchemy import text
import argparse

from db.session import SessionLocal
from db.models import Parcel


def assign_zoning_from_file(zoning_file: str, zoning_field: str = None):
    """
    Assign zoning codes to parcels based on spatial intersection with zoning boundaries
    
    Args:
        zoning_file: Path to GeoJSON/Shapefile with zoning boundaries
        zoning_field: Name of the field containing zoning codes
                     (e.g., 'ZONE_CLASS', 'ZONING', 'ZONE_CODE')
                     If None, will try to auto-detect
    
    Returns:
        Number of parcels updated
    """
    print(f"\n🗺️  Loading zoning boundaries from: {zoning_file}")
    
    # Load zoning data
    try:
        zoning_gdf = gpd.read_file(zoning_file)
        print(f"✅ Loaded {len(zoning_gdf)} zoning districts")
    except Exception as e:
        print(f"❌ Error reading zoning file: {e}")
        return 0
    
    # Show available columns
    print(f"\n📋 Available fields in zoning data:")
    for col in zoning_gdf.columns:
        print(f"   • {col}")
    
    # Auto-detect zoning field if not specified
    if zoning_field is None:
        possible_fields = ['ZONE_CLASS', 'ZONING', 'ZONE_CODE', 'ZONE', 'DISTRICT', 'ZON_CLASS']
        for field in possible_fields:
            if field in zoning_gdf.columns:
                zoning_field = field
                break
        
        if zoning_field is None:
            print(f"\n❌ Could not auto-detect zoning field.")
            print(f"   Please specify with --zoning-field")
            print(f"   Available fields: {list(zoning_gdf.columns)}")
            return 0
    
    print(f"\n✅ Using zoning field: '{zoning_field}'")
    
    # Ensure CRS matches (transform to Michigan State Plane South)
    if zoning_gdf.crs is None or zoning_gdf.crs.to_epsg() != 2898:
        print(f"🔄 Transforming zoning data to EPSG:2898...")
        zoning_gdf = zoning_gdf.to_crs(epsg=2898)
    
    # Connect to database
    db = SessionLocal()
    
    # Get all parcels
    parcels = db.query(Parcel).all()
    print(f"\n📊 Processing {len(parcels)} parcels...")
    
    updated_count = 0
    no_zone_count = 0
    error_count = 0
    
    for i, parcel in enumerate(parcels):
        try:
            # Get parcel geometry from PostGIS
            result = db.execute(text("""
                SELECT ST_AsBinary(geometry) as geom
                FROM parcels
                WHERE id = :parcel_id
            """), {"parcel_id": parcel.id}).first()
            
            if not result or not result[0]:
                error_count += 1
                continue
            
            parcel_geom = wkb.loads(bytes(result[0]))
            
            # Find which zoning district contains this parcel
            # Use centroid for faster lookup
            parcel_centroid = parcel_geom.centroid
            
            found_zone = False
            for _, zone_row in zoning_gdf.iterrows():
                if zone_row.geometry.contains(parcel_centroid):
                    zone_code = str(zone_row[zoning_field]).strip()
                    
                    # Update parcel
                    parcel.zoning_code = zone_code
                    updated_count += 1
                    found_zone = True
                    
                    if (i + 1) % 50 == 0:
                        db.commit()
                        print(f"   ✅ Processed {i + 1}/{len(parcels)} parcels... ({updated_count} updated)")
                    
                    break
            
            if not found_zone:
                no_zone_count += 1
        
        except Exception as e:
            error_count += 1
            if error_count < 5:  # Only show first few errors
                print(f"   ⚠️  Error processing parcel {parcel.parcel_id}: {e}")
    
    # Final commit
    db.commit()
    db.close()
    
    # Summary
    print(f"\n{'='*60}")
    print(f"  ZONING ASSIGNMENT COMPLETE")
    print(f"{'='*60}")
    print(f"✅ Updated: {updated_count} parcels")
    print(f"⚠️  No zone found: {no_zone_count} parcels")
    print(f"❌ Errors: {error_count} parcels")
    print(f"{'='*60}\n")
    
    return updated_count


def main():
    """CLI for assigning zoning to parcels"""
    parser = argparse.ArgumentParser(description="Assign zoning codes to parcels")
    parser.add_argument("zoning_file", help="Path to zoning boundaries GeoJSON/Shapefile")
    parser.add_argument("--zoning-field", help="Name of field containing zoning codes", default=None)
    
    args = parser.parse_args()
    
    assign_zoning_from_file(args.zoning_file, args.zoning_field)


if __name__ == "__main__":
    main()

