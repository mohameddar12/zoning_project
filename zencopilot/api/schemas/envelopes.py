"""
Pydantic schemas for envelope calculation API
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class EnvelopeRequest(BaseModel):
    """
    Request for building envelope calculation
    This is what the SketchUp plugin will send
    """
    parcel_id: str = Field(..., description="Parcel identifier")
    use_type: Optional[str] = Field(None, description="Proposed building use (optional)")
    override_setbacks: Optional[Dict[str, float]] = Field(
        None,
        description="Optional setback overrides (front, rear, side, corner_side in feet)"
    )
    override_max_height_ft: Optional[float] = Field(None, description="Override max height")
    override_max_stories: Optional[int] = Field(None, description="Override max stories")
    
    class Config:
        json_schema_extra = {
            "example": {
                "parcel_id": "02-22-280-001",
                "use_type": "residential"
            }
        }


class SetbackInfo(BaseModel):
    """Setback distances applied"""
    front: float = Field(..., description="Front setback (feet)")
    rear: float = Field(..., description="Rear setback (feet)")
    side: float = Field(..., description="Side setback (feet)")
    corner_side: Optional[float] = Field(None, description="Corner side setback (feet)")


class EnvelopeMetrics(BaseModel):
    """Calculated envelope metrics"""
    buildable_area_sqft: float = Field(..., description="Buildable footprint area (sqft)")
    max_floor_area_sqft: float = Field(..., description="Maximum total floor area (sqft)")
    max_height_ft: float = Field(..., description="Maximum building height (feet)")
    max_stories: int = Field(..., description="Maximum number of stories")
    achievable_stories: int = Field(..., description="Actually achievable stories given constraints")
    actual_far: float = Field(..., description="Achieved Floor Area Ratio")
    lot_coverage_pct: float = Field(..., description="Lot coverage percentage")
    parcel_area_sqft: float = Field(..., description="Total parcel area (sqft)")


class EnvelopeResponse(BaseModel):
    """
    Response from envelope calculation
    This is what the SketchUp plugin receives
    """
    parcel_id: str
    address: Optional[str] = None
    zoning_code: str
    zoning_name: str
    
    metrics: EnvelopeMetrics
    setbacks_applied: SetbackInfo
    
    envelope_geometry: Optional[Dict[str, Any]] = Field(
        None,
        description="GeoJSON of buildable envelope polygon"
    )
    
    constraints: List[str] = Field(
        default_factory=list,
        description="List of constraints applied"
    )
    
    warnings: List[str] = Field(
        default_factory=list,
        description="Any warnings about the calculation"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "parcel_id": "02-22-280-001",
                "address": "123 Main St",
                "zoning_code": "R2",
                "zoning_name": "Two-Family Residential",
                "metrics": {
                    "buildable_area_sqft": 3000.0,
                    "max_floor_area_sqft": 6000.0,
                    "max_height_ft": 35.0,
                    "max_stories": 2,
                    "achievable_stories": 2,
                    "actual_far": 1.2,
                    "lot_coverage_pct": 60.0,
                    "parcel_area_sqft": 5000.0
                },
                "setbacks_applied": {
                    "front": 20.0,
                    "rear": 25.0,
                    "side": 5.0,
                    "corner_side": 15.0
                }
            }
        }


class EnvelopeError(BaseModel):
    """Error response for envelope calculation"""
    error: str
    details: Optional[str] = None

