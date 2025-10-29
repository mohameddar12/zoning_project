"""
Geometry operations for building envelope calculations
"""
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from typing import Dict, Tuple, Optional
import math


def apply_setbacks(
    parcel_polygon: Polygon,
    setback_front_ft: float = 0,
    setback_rear_ft: float = 0,
    setback_side_ft: float = 0,
    setback_corner_side_ft: Optional[float] = None
) -> Polygon:
    """
    Apply setback requirements to a parcel polygon to get buildable area
    
    This creates an "interior buffer" - shrinking the parcel boundary by the setback distances.
    
    Args:
        parcel_polygon: The parcel boundary polygon (in feet)
        setback_front_ft: Front setback distance (feet)
        setback_rear_ft: Rear setback distance (feet)
        setback_side_ft: Side setback distance (feet)
        setback_corner_side_ft: Corner side setback (if different from side)
    
    Returns:
        Buildable area polygon after applying setbacks
        Returns empty polygon if setbacks consume entire parcel
    """
    if parcel_polygon.is_empty:
        return Polygon()
    
    # Handle corner side setback default
    if setback_corner_side_ft is None:
        setback_corner_side_ft = setback_side_ft
    
    try:
        # Directional setbacks implementation using a staged approach:
        # 1. Apply minimum setback uniformly to preserve maximum buildable area
        # 2. Scale the result to account for larger setbacks on specific sides
        
        min_setback = min(setback_front_ft, setback_rear_ft, setback_side_ft)
        
        # Apply the minimum setback as a uniform buffer
        buildable = parcel_polygon.buffer(-min_setback)
        
        if buildable.is_empty:
            return Polygon()
        
        # If we get a MultiPolygon, take the largest piece
        if buildable.geom_type == 'MultiPolygon':
            buildable = max(buildable.geoms, key=lambda p: p.area)
        
        # Calculate additional setbacks needed
        additional_front = setback_front_ft - min_setback
        additional_rear = setback_rear_ft - min_setback
        additional_side = setback_side_ft - min_setback
        
        # If all setbacks are equal, we're done
        if additional_front == 0 and additional_rear == 0 and additional_side == 0:
            return buildable
        
        # Get bounds of the buildable area
        minx, miny, maxx, maxy = buildable.bounds
        width = maxx - minx
        height = maxy - miny
        
        # Determine if parcel is more horizontal or vertical
        is_horizontal = width > height
        
        if is_horizontal:
            # Width is front-to-rear, height is side-to-side
            width_reduction = (additional_front + additional_rear) / width if width > 0 else 0
            height_reduction = (additional_side * 2) / height if height > 0 else 0
        else:
            # Height is front-to-rear, width is side-to-side
            height_reduction = (additional_front + additional_rear) / height if height > 0 else 0
            width_reduction = (additional_side * 2) / width if width > 0 else 0
        
        # Calculate scaling factors (ensure they don't go negative)
        x_scale = max(0, 1 - width_reduction)
        y_scale = max(0, 1 - height_reduction)
        
        # If scaling would eliminate the polygon, return empty
        if x_scale <= 0 or y_scale <= 0:
            return Polygon()
        
        # Apply scaling from centroid
        centroid = buildable.centroid
        from shapely.affinity import scale as shapely_scale
        buildable = shapely_scale(buildable, xfact=x_scale, yfact=y_scale, origin=centroid)
        
        # Final validation
        if buildable.is_empty or buildable.area < 1:
            return Polygon()
        
        return buildable
    
    except Exception as e:
        # Fallback to simple average setback approach
        print(f"Warning: Directional setback calculation failed: {e}")
        avg_setback = (setback_front_ft + setback_rear_ft + setback_side_ft * 2) / 4
        try:
            buildable = parcel_polygon.buffer(-avg_setback)
            if buildable.is_empty:
                return Polygon()
            if buildable.geom_type == 'MultiPolygon':
                buildable = max(buildable.geoms, key=lambda p: p.area)
            return buildable
        except:
            return Polygon()


def calculate_buildable_envelope(
    parcel_polygon: Polygon,
    setbacks: Dict[str, float],
    max_height_ft: float,
    max_stories: int,
    max_far: float,
    max_lot_coverage_pct: float
) -> Dict:
    """
    Calculate the complete buildable envelope for a parcel
    
    Args:
        parcel_polygon: Parcel boundary (in feet, EPSG:2898)
        setbacks: Dict with 'front', 'rear', 'side', 'corner_side' in feet
        max_height_ft: Maximum building height (feet)
        max_stories: Maximum number of stories
        max_far: Maximum Floor Area Ratio
        max_lot_coverage_pct: Maximum lot coverage (percentage)
    
    Returns:
        Dict with envelope geometry and metrics
    """
    # Calculate parcel area
    parcel_area_sqft = parcel_polygon.area
    
    # Apply setbacks to get buildable footprint
    buildable_footprint = apply_setbacks(
        parcel_polygon,
        setback_front_ft=setbacks.get('front', 0),
        setback_rear_ft=setbacks.get('rear', 0),
        setback_side_ft=setbacks.get('side', 0),
        setback_corner_side_ft=setbacks.get('corner_side')
    )
    
    # Calculate buildable footprint area
    buildable_area_sqft = buildable_footprint.area
    
    # Calculate actual lot coverage from buildable footprint
    actual_lot_coverage_pct = (buildable_area_sqft / parcel_area_sqft) * 100 if parcel_area_sqft > 0 else 0
    
    # Check if lot coverage constraint is more restrictive than setbacks
    max_coverage_area_sqft = parcel_area_sqft * (max_lot_coverage_pct / 100)
    if buildable_area_sqft > max_coverage_area_sqft:
        # Lot coverage is more restrictive, adjust buildable area
        # Scale down the buildable footprint
        scale_factor = math.sqrt(max_coverage_area_sqft / buildable_area_sqft)
        centroid = buildable_footprint.centroid
        buildable_footprint = scale_polygon(buildable_footprint, scale_factor, centroid)
        buildable_area_sqft = buildable_footprint.area
        actual_lot_coverage_pct = max_lot_coverage_pct
    
    # Calculate maximum floor area based on FAR
    max_floor_area_by_far = parcel_area_sqft * max_far
    
    # Calculate maximum floor area based on footprint and stories
    max_floor_area_by_stories = buildable_area_sqft * max_stories
    
    # Take the more restrictive constraint
    max_floor_area_sqft = min(max_floor_area_by_far, max_floor_area_by_stories)
    
    # Calculate actual achievable stories based on floor area
    if buildable_area_sqft > 0:
        achievable_stories = min(
            max_stories,
            math.floor(max_floor_area_sqft / buildable_area_sqft)
        )
    else:
        achievable_stories = 0
    
    # Calculate actual FAR achieved
    actual_far = max_floor_area_sqft / parcel_area_sqft if parcel_area_sqft > 0 else 0
    
    return {
        'envelope_geometry': buildable_footprint,
        'buildable_area_sqft': buildable_area_sqft,
        'max_floor_area_sqft': max_floor_area_sqft,
        'max_height_ft': max_height_ft,
        'max_stories': max_stories,
        'achievable_stories': achievable_stories,
        'actual_far': actual_far,
        'lot_coverage_pct': actual_lot_coverage_pct,
        'parcel_area_sqft': parcel_area_sqft,
        'constraints_applied': {
            'setbacks': setbacks,
            'max_height_ft': max_height_ft,
            'max_far': max_far,
            'max_lot_coverage_pct': max_lot_coverage_pct
        }
    }


def scale_polygon(polygon: Polygon, scale_factor: float, origin: Point = None) -> Polygon:
    """
    Scale a polygon by a factor around an origin point
    
    Args:
        polygon: Polygon to scale
        scale_factor: Scale factor (1.0 = no change, <1.0 = shrink, >1.0 = grow)
        origin: Origin point for scaling (default: centroid)
    
    Returns:
        Scaled polygon
    """
    if origin is None:
        origin = polygon.centroid
    
    ox, oy = origin.x, origin.y
    
    def scale_coords(coords):
        return [
            (ox + scale_factor * (x - ox), oy + scale_factor * (y - oy))
            for x, y in coords
        ]
    
    # Scale exterior ring
    exterior = scale_coords(polygon.exterior.coords)
    
    # Scale interior rings (holes) if any
    interiors = [scale_coords(interior.coords) for interior in polygon.interiors]
    
    return Polygon(exterior, interiors)


def calculate_setback_metrics(
    parcel_polygon: Polygon,
    buildable_polygon: Polygon
) -> Dict:
    """
    Calculate metrics about how much area was lost to setbacks
    
    Args:
        parcel_polygon: Original parcel boundary
        buildable_polygon: Buildable area after setbacks
    
    Returns:
        Dict with setback impact metrics
    """
    parcel_area = parcel_polygon.area
    buildable_area = buildable_polygon.area
    setback_area = parcel_area - buildable_area
    
    return {
        'parcel_area_sqft': parcel_area,
        'buildable_area_sqft': buildable_area,
        'setback_area_sqft': setback_area,
        'area_lost_to_setbacks_pct': (setback_area / parcel_area * 100) if parcel_area > 0 else 0
    }

