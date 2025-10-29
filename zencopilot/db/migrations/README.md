# Database Migrations

This directory contains SQL migration files for database schema changes.

## Running Migrations

### Manual Method (Python)
```bash
cd zencopilot
python db/run_migration.py db/migrations/<migration_file.sql>
```

### Direct SQL (if psql is configured)
```bash
psql $DATABASE_URL -f db/migrations/<migration_file.sql>
```

## Migration History

### 001_add_streets_and_edges.sql
**Date:** 2025-10-28  
**Purpose:** Add support for street-aware directional setbacks

**Changes:**
- Created `streets` table for street centerline data
- Created `parcel_edges` table for parcel edge classification
- Added columns to `envelope_analyses`:
  - `edge_classification` (JSON): Array of edge classification results
  - `needs_frontage_confirmation` (BOOLEAN): Flag for manual review
  - `classification_method` (VARCHAR): Method used for classification

**Impact:**
- Enables accurate directional setback calculations
- Supports front/rear/side/corner-side edge roles
- Provides confidence scores for classifications
- Allows street-based frontage detection

## Best Practices

1. **Always backup before migrations** (in production)
2. **Test migrations locally first**
3. **Use IF NOT EXISTS** clauses to make migrations idempotent
4. **Add comments** to document complex changes
5. **Number migrations sequentially** (001, 002, 003...)

## Schema Verification

After running a migration, verify the changes:

```bash
python -c "
from db import get_db
from sqlalchemy import text

db = next(get_db())
result = db.execute(text('SELECT table_name FROM information_schema.tables WHERE table_schema = \\'public\\' ORDER BY table_name'))
print([r[0] for r in result])
"
```

