"""
API endpoints for generating PDF reports
"""
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from sqlalchemy import text
from shapely import wkb

from db import get_db, Parcel, ZoningDistrict
from api.schemas.envelopes import EnvelopeRequest
from core.geometry import calculate_buildable_envelope
from services.pdf_generator_simple import generate_envelope_report_simple

router = APIRouter()


@router.post("/envelope-pdf")
def generate_envelope_pdf_report(
    request: EnvelopeRequest,
    db: Session = Depends(get_db)
):
    """
    Generate a PDF report for a building envelope analysis
    
    This endpoint calculates the envelope and returns a professional PDF report.
    Perfect for the $399 service offering!
    
    **Returns:** PDF file (application/pdf)
    """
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
    if not request.override_setbacks:
        setbacks = {
            'front': zone.setback_front_ft or 0,
            'rear': zone.setback_rear_ft or 0,
            'side': zone.setback_side_ft or 0,
            'corner_side': zone.setback_corner_side_ft
        }
    else:
        setbacks = {
            'front': request.override_setbacks.get('front', zone.setback_front_ft or 0),
            'rear': request.override_setbacks.get('rear', zone.setback_rear_ft or 0),
            'side': request.override_setbacks.get('side', zone.setback_side_ft or 0),
            'corner_side': request.override_setbacks.get('corner_side', zone.setback_corner_side_ft)
        }
    
    # Prepare other parameters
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
    
    # Prepare warnings
    warnings = []
    if envelope['buildable_area_sqft'] == 0:
        warnings.append("Setbacks consume entire parcel - no buildable area remaining")
    elif envelope['buildable_area_sqft'] < 100:
        warnings.append(f"Very small buildable area ({envelope['buildable_area_sqft']:.1f} sqft)")
    
    if envelope['achievable_stories'] < max_stories:
        warnings.append(f"Only {envelope['achievable_stories']} stories achievable due to FAR constraint")
    
    # Prepare constraints
    constraints = [
        f"Setbacks: Front={setbacks['front']}ft, Rear={setbacks['rear']}ft, Side={setbacks['side']}ft",
        f"Maximum Height: {max_height_ft} feet",
        f"Maximum Stories: {max_stories} floors",
        f"Maximum Floor Area Ratio: {max_far}",
        f"Maximum Lot Coverage: {max_lot_coverage_pct}%"
    ]
    
    # Prepare data for PDF generation
    parcel_data = {
        'parcel_id': parcel.parcel_id,
        'address': parcel.formatted_address,
        'city': parcel.city,
        'state': parcel.state
    }
    
    envelope_data = {
        'parcel_id': parcel.parcel_id,
        'address': parcel.formatted_address,
        'zoning_code': zone.code,
        'zoning_name': zone.name,
        'metrics': {
            'buildable_area_sqft': envelope['buildable_area_sqft'],
            'max_floor_area_sqft': envelope['max_floor_area_sqft'],
            'max_height_ft': max_height_ft,
            'max_stories': max_stories,
            'achievable_stories': envelope['achievable_stories'],
            'actual_far': envelope['actual_far'],
            'lot_coverage_pct': envelope['lot_coverage_pct'],
            'parcel_area_sqft': envelope['parcel_area_sqft'],
            'total_floor_area': parcel.total_floor_area
        },
        'setbacks_applied': {
            'front': setbacks['front'],
            'rear': setbacks['rear'],
            'side': setbacks['side'],
            'corner_side': setbacks.get('corner_side')
        },
        'constraints': constraints,
        'warnings': warnings
    }
    
    # Generate PDF
    try:
        pdf_bytes = generate_envelope_report_simple(parcel_data, envelope_data)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating PDF: {str(e)}"
        )
    
    # Return PDF as response
    filename = f"envelope_report_{parcel.parcel_id.replace('-', '_')}.pdf"
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


# Summary endpoint removed - focus on PDF generation for now

