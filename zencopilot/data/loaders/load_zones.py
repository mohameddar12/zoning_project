"""
Load zoning districts from CSV into database
"""
import csv
import json
import os
from pathlib import Path
from sqlalchemy import select

from db.session import SessionLocal
from db.models import ZoningDistrict


def _parse_int(value: str) -> int | None:
    """Parse integer, return None if empty/invalid"""
    if value and value.strip():
        try:
            return int(value)
        except ValueError:
            return None
    return None


def _parse_float(value: str) -> float | None:
    """Parse float, return None if empty/invalid"""
    if value and value.strip():
        try:
            return float(value)
        except ValueError:
            return None
    return None


def _parse_json(value: str) -> list | dict | None:
    """Parse JSON string, return None if empty/invalid"""
    if value and value.strip():
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return None
    return None


def load_zones_from_csv(csv_path: str = None, skip_existing: bool = True) -> int:
    """
    Load zoning districts from CSV file into database
    
    Args:
        csv_path: Path to CSV file. Defaults to data/seeds/detroit_zones.csv
        skip_existing: If True, skip districts that already exist (based on code)
    
    Returns:
        Number of districts loaded
    """
    if csv_path is None:
        # Default to seeds directory
        base_dir = Path(__file__).parent.parent
        csv_path = base_dir / "seeds" / "detroit_zones.csv"
    
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    db = SessionLocal()
    loaded_count = 0
    skipped_count = 0
    
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                code = row["code"]
                
                # Check if already exists
                if skip_existing:
                    existing = db.execute(
                        select(ZoningDistrict).where(ZoningDistrict.code == code)
                    ).scalar_one_or_none()
                    
                    if existing:
                        print(f"⏭️  Skipping {code} (already exists)")
                        skipped_count += 1
                        continue
                
                # Create new district
                district = ZoningDistrict(
                    code=code,
                    name=row["name"],
                    description=row.get("description") or None,
                    category=row.get("category") or None,
                    max_height_ft=_parse_float(row.get("max_height_ft")),
                    max_stories=_parse_int(row.get("max_stories")),
                    max_far=_parse_float(row.get("max_far")),
                    min_lot_area_sqft=_parse_float(row.get("min_lot_area_sqft")),
                    min_lot_width_ft=_parse_float(row.get("min_lot_width_ft")),
                    setback_front_ft=_parse_float(row.get("setback_front_ft")),
                    setback_rear_ft=_parse_float(row.get("setback_rear_ft")),
                    setback_side_ft=_parse_float(row.get("setback_side_ft")),
                    setback_corner_side_ft=_parse_float(row.get("setback_corner_side_ft")),
                    max_lot_coverage_pct=_parse_float(row.get("max_lot_coverage_pct")),
                    min_open_space_pct=_parse_float(row.get("min_open_space_pct")),
                    permitted_uses=_parse_json(row.get("permitted_uses")),
                    conditional_uses=_parse_json(row.get("conditional_uses")),
                    ordinance_reference=row.get("ordinance_reference") or None,
                )
                
                db.add(district)
                print(f"✅ Loaded {code}: {district.name}")
                loaded_count += 1
        
        db.commit()
        
        print(f"\n🎉 Successfully loaded {loaded_count} zoning districts")
        if skipped_count > 0:
            print(f"⏭️  Skipped {skipped_count} existing districts")
        
        return loaded_count
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error loading zones: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    """Run as script: python -m data.loaders.load_zones"""
    print("📋 Loading Detroit zoning districts from CSV...\n")
    count = load_zones_from_csv()
    print(f"\n✨ Done! Loaded {count} districts")

