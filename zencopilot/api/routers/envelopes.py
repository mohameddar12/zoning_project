"""
API endpoints for building envelope calculations
This is the core API that the SketchUp plugin calls
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from shapely import wkb
from shapely.geometry import mapping, Point
from shapely.ops import transform
from pydantic import BaseModel
import pyproj
import time

from db import get_db, Parcel, ZoningDistrict, EnvelopeAnalysis
from api.schemas.envelopes import EnvelopeRequest, EnvelopeResponse, EnvelopeMetrics, SetbackInfo
from core.geometry import calculate_buildable_envelope

router = APIRouter()


# Coordinate transformation helper
def transform_geometry_to_wgs84(geom, source_srid=2898):
    """
    Transform a geometry from a projected CRS to WGS84 (EPSG:4326)
    for display on web maps.
    """
    if geom is None or geom.is_empty:
        return geom
    
    # Create transformer from source SRID to WGS84
    project = pyproj.Transformer.from_crs(
        f"EPSG:{source_srid}",
        "EPSG:4326",
        always_xy=True
    ).transform
    
    # Transform the geometry
    return transform(project, geom)


class CoordinateRequest(BaseModel):
    """Request with coordinates to find a parcel"""
    lat: float
    lng: float
    address: str = None


@router.post("/calculate", response_model=EnvelopeResponse)
def calculate_envelope(
    request: EnvelopeRequest,
    db: Session = Depends(get_db)
):
    """
    Calculate building envelope for a parcel
    
    This is the main API endpoint that the SketchUp plugin calls.
    Given a parcel ID, it returns the buildable envelope geometry and metrics.
    
    **Flow:**
    1. Look up parcel by ID
    2. Get zoning regulations for that parcel
    3. Apply setbacks and calculate buildable area
    4. Calculate max floor area, FAR, coverage
    5. Return envelope geometry + metrics
    
    **Returns:** Buildable envelope polygon + comprehensive metrics
    """
    start_time = time.time()
    
    # Look up parcel
    parcel = db.query(Parcel).filter_by(parcel_id=request.parcel_id).first()
    if not parcel:
        raise HTTPException(
            status_code=404,
            detail=f"Parcel {request.parcel_id} not found"
        )
    
    # Check if parcel has zoning code
    if not parcel.zoning_code:
        raise HTTPException(
            status_code=400,
            detail=f"Parcel {request.parcel_id} has no zoning code assigned"
        )
    
    # Get zoning district rules
    zone = db.query(ZoningDistrict).filter_by(code=parcel.zoning_code).first()
    if not zone:
        raise HTTPException(
            status_code=404,
            detail=f"Zoning district '{parcel.zoning_code}' not found"
        )
    
    # Get parcel geometry from PostGIS
    result = db.execute(text("""
        SELECT ST_AsBinary(geometry) as geom
        FROM parcels
        WHERE parcel_id = :parcel_id
    """), {"parcel_id": request.parcel_id}).first()
    
    if not result or not result[0]:
        raise HTTPException(
            status_code=400,
            detail=f"Parcel {request.parcel_id} has no geometry"
        )
    
    parcel_geom = wkb.loads(bytes(result[0]))
    
    # Prepare setbacks (with optional overrides)
    setbacks = {
        'front': request.override_setbacks.get('front') if request.override_setbacks else zone.setback_front_ft or 0,
        'rear': request.override_setbacks.get('rear') if request.override_setbacks else zone.setback_rear_ft or 0,
        'side': request.override_setbacks.get('side') if request.override_setbacks else zone.setback_side_ft or 0,
        'corner_side': request.override_setbacks.get('corner_side') if request.override_setbacks else zone.setback_corner_side_ft
    }
    
    if not request.override_setbacks:
        setbacks = {
            'front': zone.setback_front_ft or 0,
            'rear': zone.setback_rear_ft or 0,
            'side': zone.setback_side_ft or 0,
            'corner_side': zone.setback_corner_side_ft
        }
    
    # Prepare other parameters (with optional overrides)
    max_height_ft = request.override_max_height_ft or zone.max_height_ft or 100.0
    max_stories = request.override_max_stories or zone.max_stories or 10
    max_far = zone.max_far or 5.0
    max_lot_coverage_pct = zone.max_lot_coverage_pct or 100.0
    
    # Calculate envelope
    try:
        envelope = calculate_buildable_envelope(
            parcel_polygon=parcel_geom,
            setbacks=setbacks,
            max_height_ft=max_height_ft,
            max_stories=max_stories,
            max_far=max_far,
            max_lot_coverage_pct=max_lot_coverage_pct
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error calculating envelope: {str(e)}"
        )
    
    # Prepare response
    warnings = []
    constraints = []
    
    # Check for warnings
    if envelope['buildable_area_sqft'] == 0:
        warnings.append("Setbacks consume entire parcel - no buildable area remaining")
    elif envelope['buildable_area_sqft'] < 100:
        warnings.append(f"Very small buildable area ({envelope['buildable_area_sqft']:.1f} sqft)")
    
    if envelope['achievable_stories'] < max_stories:
        warnings.append(f"Only {envelope['achievable_stories']} stories achievable due to FAR constraint")
    
    # Document constraints applied
    constraints.append(f"Setbacks: Front={setbacks['front']}ft, Rear={setbacks['rear']}ft, Side={setbacks['side']}ft")
    constraints.append(f"Max Height: {max_height_ft}ft")
    constraints.append(f"Max Stories: {max_stories}")
    constraints.append(f"Max FAR: {max_far}")
    constraints.append(f"Max Lot Coverage: {max_lot_coverage_pct}%")
    
    # Convert envelope geometry to GeoJSON (for web display)
    # Transform from projected coordinates (EPSG:2898) to WGS84 (EPSG:4326)
    envelope_geojson = None
    if not envelope['envelope_geometry'].is_empty:
        # Transform to WGS84 for web map display
        envelope_wgs84 = transform_geometry_to_wgs84(envelope['envelope_geometry'])
        envelope_geojson = mapping(envelope_wgs84)
    
    # Save analysis to database for history/caching
    try:
        analysis = EnvelopeAnalysis(
            parcel_id=parcel.id,
            zoning_code=parcel.zoning_code,
            use_type=request.use_type,
            buildable_area_sqft=envelope['buildable_area_sqft'],
            max_buildable_height_ft=max_height_ft,
            max_stories=max_stories,
            max_floor_area_sqft=envelope['max_floor_area_sqft'],
            actual_far=envelope['actual_far'],
            lot_coverage_pct=envelope['lot_coverage_pct'],
            setbacks_applied=setbacks,
            constraints=constraints,
            warnings=warnings,
            status="completed",
            processing_time_ms=int((time.time() - start_time) * 1000)
        )
        
        # Set envelope geometry in PostGIS
        if not envelope['envelope_geometry'].is_empty:
            db.add(analysis)
            db.flush()
            
            envelope_wkb = wkb.dumps(envelope['envelope_geometry'], hex=True, srid=2898)
            db.execute(text("""
                UPDATE envelope_analyses 
                SET envelope_geometry = :geom
                WHERE id = :analysis_id
            """), {
                "geom": envelope_wkb,
                "analysis_id": analysis.id
            })
        
        db.commit()
    except Exception as e:
        # Don't fail the request if we can't save to database
        print(f"Warning: Could not save envelope analysis: {e}")
        db.rollback()
    
    # Build response
    return EnvelopeResponse(
        parcel_id=parcel.parcel_id,
        address=parcel.formatted_address,
        zoning_code=zone.code,
        zoning_name=zone.name,
        metrics=EnvelopeMetrics(
            buildable_area_sqft=envelope['buildable_area_sqft'],
            max_floor_area_sqft=envelope['max_floor_area_sqft'],
            max_height_ft=max_height_ft,
            max_stories=max_stories,
            achievable_stories=envelope['achievable_stories'],
            actual_far=envelope['actual_far'],
            lot_coverage_pct=envelope['lot_coverage_pct'],
            parcel_area_sqft=envelope['parcel_area_sqft']
        ),
        setbacks_applied=SetbackInfo(
            front=setbacks['front'],
            rear=setbacks['rear'],
            side=setbacks['side'],
            corner_side=setbacks.get('corner_side')
        ),
        envelope_geometry=envelope_geojson,
        constraints=constraints,
        warnings=warnings
    )


@router.post("/calculate-by-coordinates", response_model=EnvelopeResponse)
def calculate_envelope_by_coordinates(
    request: CoordinateRequest,
    db: Session = Depends(get_db)
):
    """
    Calculate building envelope for a parcel by coordinates
    
    This endpoint finds the parcel at the given coordinates and calculates
    the buildable envelope for it. Used for address-based searches.
    
    **Flow:**
    1. Find parcel that contains the given point
    2. Call the main calculate_envelope logic
    
    **Returns:** Buildable envelope polygon + comprehensive metrics
    """
    # Create a point from the coordinates (WGS84 / EPSG:4326)
    # Note: PostGIS uses (lng, lat) order (x, y)
    point_wkt = f'POINT({request.lng} {request.lat})'
    
    # Query parcels near this point
    # Geocoded addresses often point to the street, not the parcel centroid
    # So we'll find the nearest parcel within a reasonable distance (500m)
    
    # First try exact containment
    srid_query = text("SELECT ST_SRID(geometry) FROM parcels LIMIT 1")
    srid_result = db.execute(srid_query).fetchone()
    parcel_srid = srid_result[0] if srid_result else 4326
    
    containment_query = text(f"""
        SELECT parcel_id
        FROM parcels
        WHERE ST_Contains(
            geometry,
            ST_Transform(ST_GeomFromText(:point_wkt, 4326), {parcel_srid})
        )
        LIMIT 1
    """)
    
    result = db.execute(containment_query, {"point_wkt": point_wkt}).fetchone()
    
    # If no exact match, find the nearest parcel within 500m
    if not result:
        nearest_query = text("""
            SELECT parcel_id,
                   ST_Distance(
                       ST_Transform(geometry, 4326),
                       ST_GeomFromText(:point_wkt, 4326)
                   ) as distance
            FROM parcels
            WHERE ST_DWithin(
                ST_Transform(geometry, 4326),
                ST_GeomFromText(:point_wkt, 4326),
                0.005  -- ~500 meters in degrees
            )
            ORDER BY distance
            LIMIT 1
        """)
        
        result = db.execute(nearest_query, {"point_wkt": point_wkt}).fetchone()
        
        if not result:
            raise HTTPException(
                status_code=404,
                detail=f"No parcel found near coordinates ({request.lat}, {request.lng}). " +
                       f"The location might be outside Detroit city limits."
            )
    
    parcel_id = result[0]
    
    # Now use the existing calculate_envelope logic
    envelope_request = EnvelopeRequest(parcel_id=parcel_id)
    return calculate_envelope(envelope_request, db)

