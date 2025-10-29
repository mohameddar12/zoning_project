# 🗺️ Adding Zoning Data to Your Real Parcels

## Current Status

✅ **400 real Detroit parcels** loaded  
❌ **No zoning codes** assigned yet  
✅ **10 zoning districts** ready (R1, R2, R3, R4, B2, B4, B6, M1, M2, SD1)

---

## Option 1: Download Detroit Zoning Map (Recommended)

### Step 1: Find Zoning Data

The Detroit Open Data Portal is now open in your browser. Search for:

**Search terms to try:**
- "zoning"
- "zoning districts"
- "zoning boundaries"
- "land use"
- "zoning map"

**What you're looking for:**
- A dataset with **zoning district boundaries**
- Format: GeoJSON or Shapefile
- Should have a **zoning code field** (e.g., "ZONE_CLASS", "ZONING", "ZONE_CODE")

### Step 2: Download the Zoning Data

Once you find it:
1. Click "Export" or "Download"
2. Choose **GeoJSON** format
3. Save to: `~/Downloads/detroit_zoning.geojson`

### Step 3: Cross-Reference with Parcels

I'll create a script to match parcels with zoning districts using spatial intersection.

---

## Option 2: Use Existing Zoning Assignments (If your parcel data had it)

Check if your parcel data originally had zoning but we lost it:

```bash
cd zencopilot
head -20 ~/Downloads/detroit_parcels.geojson
```

Look for fields like:
- `ZONING`
- `ZONE`
- `ZONE_CLASS`
- `ZONE_CODE`

If you see one, I can reload the data and extract the zoning field.

---

## Option 3: API/Online Lookup (Slower but works)

If Detroit has a zoning lookup API, we can:
1. Loop through each parcel
2. Look up its zoning by coordinates or address
3. Update the database

---

## Option 4: Manual Assignment (For testing)

Assign zoning codes manually to a few key parcels for testing:

```sql
-- Update specific parcels with zoning
UPDATE parcels SET zoning_code = 'R2' WHERE parcel_id = '16015248.';
UPDATE parcels SET zoning_code = 'R3' WHERE parcel_id = '18010250.';
-- etc.
```

---

## Once You Have Zoning Data

### Automated Spatial Join (Best)

If you have a zoning boundaries GeoJSON:

```bash
python -m data.loaders.assign_zoning ~/Downloads/detroit_zoning.geojson
```

This will:
- Load zoning boundaries
- Find which zone each parcel falls into
- Update all 400 parcels with correct zoning codes

### Manual Update (For a Few Parcels)

```python
from db import SessionLocal, Parcel

db = SessionLocal()

# Update parcels manually
db.query(Parcel).filter(Parcel.parcel_id == '16015248.').update({'zoning_code': 'R2'})
db.commit()
```

---

## What Zoning Codes to Use?

You already have these districts defined:

| Code | Name | Category |
|------|------|----------|
| R1 | Single-Family Residential | Residential |
| R2 | Two-Family Residential | Residential |
| R3 | Low-Density Multi-Family | Residential |
| R4 | Medium-Density Multi-Family | Residential |
| B2 | Local Business and Residential | Mixed-Use |
| B4 | General Business | Commercial |
| B6 | General Service | Commercial |
| M1 | Light Industrial | Industrial |
| M2 | Restricted Industrial | Industrial |
| SD1 | Special Development Mixed-Use | Mixed-Use |

Match Detroit's zoning codes to these (or add more zones if needed).

---

## Next Steps

1. **Search** on data.detroitmi.gov for "zoning" (portal is open)
2. **Download** the zoning boundaries GeoJSON
3. **Tell me** once you have it, and I'll create the script to assign zoning to all 400 parcels!

---

## Alternative: Start Selling Now

If you want to start testing your $399 service immediately:

1. **Manually add zoning** to 10-20 key parcels
2. **Test your PDFs** with those parcels
3. **Add more zoning** as you get more clients

This lets you start making money while you work on the full dataset!

---

**The portal is open in your browser - search for "zoning" and let me know what you find!**

