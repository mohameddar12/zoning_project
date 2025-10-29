"""
FastAPI application entry point
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager

from core.config import get_settings
from db import init_db, get_db, Parcel, ZoningDistrict
from api.routers import envelopes, reports

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan - runs on startup and shutdown
    """
    # Startup
    print(f"🚀 Starting Zoning Envelope Copilot API")
    print(f"📍 Environment: {settings.env}")
    print(f"🗄️  Database: {settings.db_name}")
    
    # Initialize database tables
    init_db()
    print("✅ Database initialized")
    
    yield
    
    # Shutdown
    print("👋 Shutting down Zoning Envelope Copilot API")


app = FastAPI(
    title="Zoning Envelope Copilot",
    description="API for generating buildable envelopes from zoning regulations",
    version="0.1.0",
    lifespan=lifespan,
)

# Add CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(envelopes.router, prefix="/envelope", tags=["Envelope Calculation"])
app.include_router(reports.router, prefix="/reports", tags=["PDF Reports"])


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Zoning Envelope Copilot API",
        "version": "0.1.0",
        "status": "running",
        "environment": settings.env
    }


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint - verifies database connection
    """
    try:
        # Test database connection
        parcel_count = db.query(Parcel).count()
        zone_count = db.query(ZoningDistrict).count()
        
        return {
            "status": "healthy",
            "database": "connected",
            "parcels": parcel_count,
            "zones": zone_count
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }


@app.get("/config")
def get_config():
    """
    Get current configuration (for debugging)
    Don't expose in production!
    """
    if not settings.is_development:
        return {"error": "Config endpoint disabled in production"}
    
    return {
        "env": settings.env,
        "database": settings.db_name,
        "postgis_srid": settings.postgis_srid,
        "debug": settings.debug
    }


@app.get("/zones")
def list_zones(db: Session = Depends(get_db)):
    """
    List all available zoning districts
    """
    zones = db.query(ZoningDistrict).order_by(ZoningDistrict.code).all()
    
    return [
        {
            "code": z.code,
            "name": z.name,
            "category": z.category,
            "max_height_ft": z.max_height_ft,
            "max_stories": z.max_stories,
            "max_far": z.max_far,
            "setbacks": {
                "front": z.setback_front_ft,
                "rear": z.setback_rear_ft,
                "side": z.setback_side_ft,
                "corner_side": z.setback_corner_side_ft,
            },
            "ordinance_reference": z.ordinance_reference
        }
        for z in zones
    ]

