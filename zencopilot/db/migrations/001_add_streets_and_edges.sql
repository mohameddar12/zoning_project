-- Migration: Add streets and parcel_edges tables for street-aware directional setbacks
-- Date: 2025-10-28

-- Streets/ROW table
CREATE TABLE IF NOT EXISTS streets (
    id SERIAL PRIMARY KEY,
    street_name VARCHAR(255),
    street_type VARCHAR(50),  -- 'centerline' or 'row_polygon'
    geometry GEOMETRY(LINESTRING, 2898),
    length_ft FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_streets_geom ON streets USING GIST(geometry);
CREATE INDEX IF NOT EXISTS idx_streets_name ON streets(street_name);

-- Parcel edges table
CREATE TABLE IF NOT EXISTS parcel_edges (
    id SERIAL PRIMARY KEY,
    parcel_id INTEGER REFERENCES parcels(id) ON DELETE CASCADE,
    edge_number INTEGER,  -- 0, 1, 2, 3... (ordered)
    geometry GEOMETRY(LINESTRING, 2898),
    
    -- Computed attributes
    length_ft FLOAT,
    bearing_deg FLOAT,  -- 0-360, normalized to 0-180 for matching
    
    -- Street matching results
    nearest_street_id INTEGER REFERENCES streets(id),
    dist_to_street_ft FLOAT,
    angle_to_street_deg FLOAT,  -- 0-90 (folded)
    
    -- Classified role
    role VARCHAR(20),  -- 'front', 'rear', 'side', 'corner_side', 'unknown'
    role_confidence FLOAT,  -- 0.0-1.0
    
    -- Applied setback
    setback_ft FLOAT,
    
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(parcel_id, edge_number)
);

CREATE INDEX IF NOT EXISTS idx_parcel_edges_parcel ON parcel_edges(parcel_id);
CREATE INDEX IF NOT EXISTS idx_parcel_edges_geom ON parcel_edges USING GIST(geometry);
CREATE INDEX IF NOT EXISTS idx_parcel_edges_role ON parcel_edges(role);

-- Add new columns to envelope_analyses table
ALTER TABLE envelope_analyses 
    ADD COLUMN IF NOT EXISTS edge_classification JSON,
    ADD COLUMN IF NOT EXISTS needs_frontage_confirmation BOOLEAN DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS classification_method VARCHAR(50);

-- Add comments for documentation
COMMENT ON TABLE streets IS 'Street centerlines for edge classification and frontage detection';
COMMENT ON TABLE parcel_edges IS 'Ordered edges of parcel boundaries with street-aware role classification';
COMMENT ON COLUMN parcel_edges.role IS 'Edge role: front (street-facing), rear (opposite front), side (perpendicular), corner_side (corner lot adjacent street)';
COMMENT ON COLUMN parcel_edges.role_confidence IS 'Classification confidence score 0.0-1.0, values below 0.7 may need manual verification';
COMMENT ON COLUMN envelope_analyses.edge_classification IS 'Array of edge classification results: [{"edge_id": 1, "role": "front", "confidence": 0.95}, ...]';
COMMENT ON COLUMN envelope_analyses.classification_method IS 'Method used: street_aware, geocode_fallback, manual, or average';

