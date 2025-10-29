"""
Calculate zoning metrics and compliance checks
"""
from typing import Dict, List


def calculate_far(floor_area_sqft: float, lot_area_sqft: float) -> float:
    """
    Calculate Floor Area Ratio (FAR)
    
    FAR = Total Floor Area / Lot Area
    
    Args:
        floor_area_sqft: Total floor area of all stories (sqft)
        lot_area_sqft: Total lot/parcel area (sqft)
    
    Returns:
        FAR as a decimal (e.g., 2.0 means building floor area is 2x the lot size)
    """
    if lot_area_sqft <= 0:
        return 0.0
    return floor_area_sqft / lot_area_sqft


def calculate_lot_coverage(building_footprint_sqft: float, lot_area_sqft: float) -> float:
    """
    Calculate lot coverage percentage
    
    Lot Coverage = Building Footprint / Lot Area * 100
    
    Args:
        building_footprint_sqft: Building footprint area (sqft)
        lot_area_sqft: Total lot/parcel area (sqft)
    
    Returns:
        Lot coverage as a percentage
    """
    if lot_area_sqft <= 0:
        return 0.0
    return (building_footprint_sqft / lot_area_sqft) * 100


def check_compliance(
    proposed: Dict,
    zoning_rules: Dict
) -> Dict:
    """
    Check if a proposed building complies with zoning rules
    
    Args:
        proposed: Dict with proposed building metrics
            - height_ft: Proposed height
            - stories: Number of stories
            - floor_area_sqft: Total floor area
            - footprint_sqft: Building footprint
            - lot_area_sqft: Lot area
        zoning_rules: Dict with zoning regulations
            - max_height_ft: Maximum height
            - max_stories: Maximum stories
            - max_far: Maximum FAR
            - max_lot_coverage_pct: Maximum lot coverage
    
    Returns:
        Dict with compliance results
    """
    violations = []
    warnings = []
    
    # Check height
    if proposed.get('height_ft') and zoning_rules.get('max_height_ft'):
        if proposed['height_ft'] > zoning_rules['max_height_ft']:
            violations.append({
                'type': 'height',
                'message': f"Height {proposed['height_ft']}ft exceeds maximum {zoning_rules['max_height_ft']}ft",
                'proposed': proposed['height_ft'],
                'allowed': zoning_rules['max_height_ft']
            })
    
    # Check stories
    if proposed.get('stories') and zoning_rules.get('max_stories'):
        if proposed['stories'] > zoning_rules['max_stories']:
            violations.append({
                'type': 'stories',
                'message': f"Stories {proposed['stories']} exceeds maximum {zoning_rules['max_stories']}",
                'proposed': proposed['stories'],
                'allowed': zoning_rules['max_stories']
            })
    
    # Check FAR
    if proposed.get('floor_area_sqft') and proposed.get('lot_area_sqft') and zoning_rules.get('max_far'):
        proposed_far = calculate_far(proposed['floor_area_sqft'], proposed['lot_area_sqft'])
        if proposed_far > zoning_rules['max_far']:
            violations.append({
                'type': 'far',
                'message': f"FAR {proposed_far:.2f} exceeds maximum {zoning_rules['max_far']:.2f}",
                'proposed': proposed_far,
                'allowed': zoning_rules['max_far']
            })
    
    # Check lot coverage
    if proposed.get('footprint_sqft') and proposed.get('lot_area_sqft') and zoning_rules.get('max_lot_coverage_pct'):
        proposed_coverage = calculate_lot_coverage(proposed['footprint_sqft'], proposed['lot_area_sqft'])
        if proposed_coverage > zoning_rules['max_lot_coverage_pct']:
            violations.append({
                'type': 'lot_coverage',
                'message': f"Lot coverage {proposed_coverage:.1f}% exceeds maximum {zoning_rules['max_lot_coverage_pct']:.1f}%",
                'proposed': proposed_coverage,
                'allowed': zoning_rules['max_lot_coverage_pct']
            })
    
    # Calculate compliance score
    total_checks = len(violations) + len(warnings) + 1
    passed_checks = total_checks - len(violations)
    compliance_score = (passed_checks / total_checks) * 100
    
    return {
        'is_compliant': len(violations) == 0,
        'compliance_score': compliance_score,
        'violations': violations,
        'warnings': warnings
    }


def calculate_development_potential(
    lot_area_sqft: float,
    buildable_area_sqft: float,
    max_far: float,
    max_stories: int,
    max_height_ft: float,
    typical_story_height_ft: float = 12.0
) -> Dict:
    """
    Calculate the maximum development potential for a parcel
    
    Args:
        lot_area_sqft: Total lot area
        buildable_area_sqft: Buildable footprint area after setbacks
        max_far: Maximum FAR allowed
        max_stories: Maximum stories allowed
        max_height_ft: Maximum height allowed
        typical_story_height_ft: Typical floor-to-floor height
    
    Returns:
        Dict with development potential metrics
    """
    # Calculate max floor area by FAR
    max_floor_area_by_far = lot_area_sqft * max_far
    
    # Calculate max floor area by stories
    max_floor_area_by_stories = buildable_area_sqft * max_stories
    
    # Calculate max stories by height
    max_stories_by_height = int(max_height_ft / typical_story_height_ft)
    
    # Take most restrictive
    max_floor_area = min(max_floor_area_by_far, max_floor_area_by_stories)
    achievable_stories = min(max_stories, max_stories_by_height)
    
    # Calculate actual FAR achieved
    actual_far = max_floor_area / lot_area_sqft if lot_area_sqft > 0 else 0
    
    return {
        'max_floor_area_sqft': max_floor_area,
        'achievable_stories': achievable_stories,
        'actual_far': actual_far,
        'limiting_factor': _determine_limiting_factor(
            max_floor_area_by_far,
            max_floor_area_by_stories,
            max_stories_by_height,
            max_stories
        )
    }


def _determine_limiting_factor(
    max_by_far: float,
    max_by_stories: float,
    stories_by_height: int,
    max_stories: int
) -> str:
    """Determine which regulation is the limiting factor"""
    if max_by_far < max_by_stories:
        return "FAR"
    elif stories_by_height < max_stories:
        return "Height"
    elif max_by_stories <= max_by_far:
        return "Stories"
    else:
        return "Lot Coverage"

