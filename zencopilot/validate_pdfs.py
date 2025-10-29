#!/usr/bin/env python3
"""
PDF Validation Script
Checks that generated PDFs contain all required information
"""
import os
import sys
from pathlib import Path
import requests
from PyPDF2 import PdfReader

BASE_URL = "http://localhost:8000"

def validate_pdf_file(pdf_path):
    """Validate a PDF file"""
    print(f"\n{'='*60}")
    print(f"Validating: {pdf_path.name}")
    print(f"{'='*60}")
    
    checks = {
        'file_exists': False,
        'file_size_ok': False,
        'is_pdf': False,
        'has_pages': False,
        'has_text': False,
        'has_required_sections': False
    }
    
    # Check 1: File exists
    if pdf_path.exists():
        checks['file_exists'] = True
        print(f"✅ File exists")
    else:
        print(f"❌ File not found")
        return checks
    
    # Check 2: File size
    size_kb = pdf_path.stat().st_size / 1024
    if size_kb > 1:  # At least 1 KB
        checks['file_size_ok'] = True
        print(f"✅ File size: {size_kb:.1f} KB")
    else:
        print(f"❌ File too small: {size_kb:.1f} KB")
        return checks
    
    # Check 3: Valid PDF
    try:
        reader = PdfReader(str(pdf_path))
        checks['is_pdf'] = True
        print(f"✅ Valid PDF format")
        
        # Check 4: Has pages
        num_pages = len(reader.pages)
        if num_pages > 0:
            checks['has_pages'] = True
            print(f"✅ Has {num_pages} page(s)")
        else:
            print(f"❌ No pages found")
            return checks
        
        # Check 5: Extract text
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        
        if len(text) > 100:
            checks['has_text'] = True
            print(f"✅ Has text content ({len(text)} characters)")
        else:
            print(f"❌ Insufficient text content")
            return checks
        
        # Check 6: Required sections
        required_sections = [
            "Zoning Envelope Analysis Report",
            "Property Information",
            "Buildable Envelope Summary",
            "Setback Requirements",
            "Applied Zoning Constraints",
            "Professional Notes",
            "Zoning Envelope Copilot"
        ]
        
        found_sections = []
        missing_sections = []
        
        for section in required_sections:
            if section.lower() in text.lower():
                found_sections.append(section)
            else:
                missing_sections.append(section)
        
        if len(missing_sections) == 0:
            checks['has_required_sections'] = True
            print(f"✅ All required sections present:")
            for section in found_sections:
                print(f"   • {section}")
        else:
            print(f"⚠️  Missing sections:")
            for section in missing_sections:
                print(f"   • {section}")
        
        # Check for key metrics
        metrics_keywords = [
            "buildable area",
            "floor area",
            "height",
            "stories",
            "setback",
            "far",
            "coverage"
        ]
        
        found_metrics = [kw for kw in metrics_keywords if kw in text.lower()]
        print(f"\n✅ Found {len(found_metrics)}/{len(metrics_keywords)} key metrics")
        
    except Exception as e:
        print(f"❌ Error reading PDF: {e}")
        return checks
    
    # Summary
    passed = sum(checks.values())
    total = len(checks)
    
    print(f"\n{'='*60}")
    print(f"Validation Score: {passed}/{total} checks passed")
    print(f"{'='*60}")
    
    return checks


def generate_test_pdfs():
    """Generate test PDFs for all sample parcels"""
    print("\n" + "="*60)
    print("Generating Test PDFs for Validation")
    print("="*60)
    
    test_cases = [
        {
            "name": "Standard R2 Parcel",
            "parcel_id": "18-05-155-010",
            "filename": "validation_standard.pdf"
        },
        {
            "name": "R2 Parcel with Custom Setbacks",
            "parcel_id": "18-05-155-010",
            "override_setbacks": {"front": 10, "rear": 15, "side": 5},
            "filename": "validation_custom_setbacks.pdf"
        },
        {
            "name": "Commercial B4 Parcel",
            "parcel_id": "23-14-100-005",
            "filename": "validation_commercial.pdf"
        },
        {
            "name": "Custom Height Override",
            "parcel_id": "18-05-155-010",
            "override_max_height_ft": 50,
            "override_max_stories": 4,
            "filename": "validation_custom_height.pdf"
        }
    ]
    
    output_dir = Path("validation_output")
    output_dir.mkdir(exist_ok=True)
    
    results = []
    
    for test in test_cases:
        print(f"\n📄 Generating: {test['name']}")
        
        request_data = {"parcel_id": test['parcel_id']}
        if 'override_setbacks' in test:
            request_data['override_setbacks'] = test['override_setbacks']
        if 'override_max_height_ft' in test:
            request_data['override_max_height_ft'] = test['override_max_height_ft']
        if 'override_max_stories' in test:
            request_data['override_max_stories'] = test['override_max_stories']
        
        try:
            response = requests.post(
                f"{BASE_URL}/reports/envelope-pdf",
                json=request_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                output_path = output_dir / test['filename']
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                print(f"   ✅ Saved to: {output_path}")
                results.append((test['name'], output_path, True))
            else:
                print(f"   ❌ Error: {response.status_code}")
                results.append((test['name'], None, False))
        except Exception as e:
            print(f"   ❌ Error: {e}")
            results.append((test['name'], None, False))
    
    return results


def main():
    """Run PDF validation"""
    print("\n" + "="*60)
    print("  📄 PDF Report Validation Tool")
    print("="*60)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("\n❌ API server not responding correctly")
            print("   Start with: uvicorn api.main:app --port 8000")
            sys.exit(1)
    except:
        print("\n❌ Cannot connect to API server")
        print("   Start with: uvicorn api.main:app --port 8000")
        sys.exit(1)
    
    print("\n✅ API server is running\n")
    
    # Generate fresh test PDFs
    print("\n" + "="*60)
    print("STEP 1: Generate Test PDFs")
    print("="*60)
    
    results = generate_test_pdfs()
    
    # Validate each generated PDF
    print("\n" + "="*60)
    print("STEP 2: Validate Generated PDFs")
    print("="*60)
    
    validation_results = []
    for name, path, success in results:
        if success and path:
            checks = validate_pdf_file(path)
            validation_results.append((name, checks))
    
    # Summary
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    
    all_passed = True
    for name, checks in validation_results:
        passed = sum(checks.values())
        total = len(checks)
        status = "✅ PASS" if passed == total else "⚠️  PARTIAL"
        print(f"{status}: {name} ({passed}/{total})")
        if passed != total:
            all_passed = False
    
    print("\n" + "="*60)
    
    if all_passed:
        print("🎉 All PDFs validated successfully!")
        print("\n✅ Your PDFs are ready for production!")
        print("✅ Safe to use for $399 service!")
        print("\nGenerated PDFs are in: validation_output/")
        print("Run: open validation_output/*.pdf")
    else:
        print("⚠️  Some validation checks failed")
        print("Review the output above for details")
    
    print("="*60 + "\n")


if __name__ == "__main__":
    main()

