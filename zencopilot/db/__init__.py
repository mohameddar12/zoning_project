"""
Database package - models and session
"""
from db.session import Base, engine, get_db, SessionLocal
from db.models import Parcel, ZoningDistrict, EnvelopeAnalysis

__all__ = [
    "Base",
    "engine", 
    "get_db",
    "SessionLocal",
    "Parcel",
    "ZoningDistrict",
    "EnvelopeAnalysis",
]


def init_db():
    """
    Create all database tables
    Call this during application startup
    """
    Base.metadata.create_all(bind=engine)
