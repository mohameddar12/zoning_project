"""
SQLAlchemy models for Zoning Envelope Copilot
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from datetime import datetime

from db.session import Base


class Parcel(Base):
    """
    Parcel/lot model - represents individual land parcels
    """
    __tablename__ = "parcels"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Identifiers
    parcel_id = Column(String(50), unique=True, index=True, nullable=False)
    address = Column(String(255))
    city = Column(String(100), default="Detroit")
    state = Column(String(2), default="MI")
    zip_code = Column(String(10))
    
    # Geometry - stored in Michigan State Plane South (EPSG:2898, feet)
    geometry = Column(Geometry("POLYGON", srid=2898))
    centroid = Column(Geometry("POINT", srid=2898))
    
    # Dimensions (in feet)
    area_sqft = Column(Float)  # Lot size (land area)
    frontage_ft = Column(Float)  # Street frontage
    depth_ft = Column(Float)     # Lot depth
    total_floor_area = Column(Float)  # Total building floor area (all floors combined)
    
    # Zoning
    zoning_code = Column(String(20), index=True)
    
    # Ownership (optional)
    owner_name = Column(String(255))
    
    # Metadata
    data_source = Column(String(100))  # e.g., "Detroit Open Data", "Manual Entry"
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    envelopes = relationship("EnvelopeAnalysis", back_populates="parcel")
    
    @property
    def formatted_address(self) -> str:
        """Return fully formatted address"""
        parts = []
        if self.address:
            parts.append(self.address)
        if self.city:
            parts.append(self.city)
        if self.state:
            if self.zip_code:
                parts.append(f"{self.state} {self.zip_code}")
            else:
                parts.append(self.state)
        elif self.zip_code:
            parts.append(self.zip_code)
        
        return ", ".join(parts) if parts else "Address Unknown"


class ZoningDistrict(Base):
    """
    Zoning district rules - the core regulations for each district
    """
    __tablename__ = "zoning_districts"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # District identification
    code = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(String(50))  # "Residential", "Commercial", "Industrial", "Mixed-Use"
    
    # Building envelope rules (all measurements in feet)
    max_height_ft = Column(Float)
    max_stories = Column(Integer)
    max_far = Column(Float)  # Floor Area Ratio
    
    # Lot requirements
    min_lot_area_sqft = Column(Float)
    min_lot_width_ft = Column(Float)
    
    # Setback requirements (feet from property lines)
    setback_front_ft = Column(Float)
    setback_rear_ft = Column(Float)
    setback_side_ft = Column(Float)
    setback_corner_side_ft = Column(Float)  # For corner lots
    
    # Coverage requirements (percentages)
    max_lot_coverage_pct = Column(Float)  # Max % of lot that can be covered by building
    min_open_space_pct = Column(Float)    # Min % of lot that must remain open
    
    # Permitted uses (stored as JSON array)
    permitted_uses = Column(JSON)  # ["single-family", "duplex", etc.]
    conditional_uses = Column(JSON)  # Uses requiring special approval
    
    # Additional rules (flexible JSON for district-specific regulations)
    additional_rules = Column(JSON)
    
    # Reference info
    ordinance_reference = Column(String(100))
    effective_date = Column(DateTime)
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class EnvelopeAnalysis(Base):
    """
    Store generated envelope analyses - for caching and history
    """
    __tablename__ = "envelope_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    parcel_id = Column(Integer, ForeignKey("parcels.id"), nullable=False)
    
    # Analysis parameters
    zoning_code = Column(String(20))
    use_type = Column(String(50))  # Proposed use
    custom_params = Column(JSON)   # Any custom overrides
    
    # Results - buildable envelope
    buildable_area_sqft = Column(Float)
    max_buildable_height_ft = Column(Float)
    max_stories = Column(Integer)
    max_floor_area_sqft = Column(Float)
    actual_far = Column(Float)
    lot_coverage_pct = Column(Float)
    
    # Envelope geometry (the 3D buildable volume, stored as 2D footprint)
    envelope_geometry = Column(Geometry("POLYGON", srid=2898))
    
    # Applied constraints
    setbacks_applied = Column(JSON)  # {"front": 20, "rear": 25, "side": 5}
    constraints = Column(JSON)       # List of constraints applied
    warnings = Column(JSON)          # Any warnings or issues
    
    # Edge classification (for street-aware setbacks)
    edge_classification = Column(JSON)  # [{"edge_id": 1, "role": "front", "confidence": 0.95}, ...]
    needs_frontage_confirmation = Column(Boolean, default=False)
    classification_method = Column(String(50))  # 'street_aware', 'geocode_fallback', 'manual', 'average'
    
    # Status
    status = Column(String(20), default="completed")  # completed, failed, in_progress
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now())
    created_by = Column(String(100))  # User/API key
    processing_time_ms = Column(Integer)
    
    # Relationships
    parcel = relationship("Parcel", back_populates="envelopes")


class Street(Base):
    """
    Street centerlines for edge classification and frontage detection
    """
    __tablename__ = "streets"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Street identification
    street_name = Column(String(255))
    street_type = Column(String(50))  # 'centerline' or 'row_polygon'
    
    # Geometry - stored in Michigan State Plane South (EPSG:2898, feet)
    geometry = Column(Geometry("LINESTRING", srid=2898))
    length_ft = Column(Float)
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    parcel_edges = relationship("ParcelEdge", back_populates="nearest_street")


class ParcelEdge(Base):
    """
    Ordered edges of parcel boundaries with street-aware role classification
    """
    __tablename__ = "parcel_edges"
    
    id = Column(Integer, primary_key=True, index=True)
    parcel_id = Column(Integer, ForeignKey("parcels.id", ondelete="CASCADE"), nullable=False, index=True)
    edge_number = Column(Integer, nullable=False)  # 0, 1, 2, 3... (ordered)
    
    # Edge geometry - stored in Michigan State Plane South (EPSG:2898, feet)
    geometry = Column(Geometry("LINESTRING", srid=2898))
    
    # Computed attributes
    length_ft = Column(Float)
    bearing_deg = Column(Float)  # 0-360, normalized to 0-180 for matching
    
    # Street matching results
    nearest_street_id = Column(Integer, ForeignKey("streets.id"))
    dist_to_street_ft = Column(Float)
    angle_to_street_deg = Column(Float)  # 0-90 (folded)
    
    # Classified role
    role = Column(String(20))  # 'front', 'rear', 'side', 'corner_side', 'unknown'
    role_confidence = Column(Float)  # 0.0-1.0
    
    # Applied setback
    setback_ft = Column(Float)
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    parcel = relationship("Parcel", foreign_keys=[parcel_id])
    nearest_street = relationship("Street", back_populates="parcel_edges")

