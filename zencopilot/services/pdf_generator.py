"""
PDF Report Generator for Zoning Envelope Analysis
Uses WeasyPrint to generate professional PDF reports
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path
import io

from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration

# Template directory
TEMPLATE_DIR = Path(__file__).parent / "templates"


def generate_envelope_report(
    parcel_data: Dict[str, Any],
    envelope_data: Dict[str, Any],
    output_path: Optional[str] = None,
    include_map: bool = True
) -> bytes:
    """
    Generate a PDF report for a zoning envelope analysis
    
    Args:
        parcel_data: Parcel information (id, address, zoning, etc.)
        envelope_data: Envelope calculation results
        output_path: Optional path to save PDF (if None, returns bytes)
        include_map: Whether to include a site map (future enhancement)
    
    Returns:
        PDF file as bytes
    """
    # Generate HTML content
    html_content = _generate_html_report(parcel_data, envelope_data, include_map)
    
    # Create CSS for styling
    css_content = _get_report_css()
    
    # Configure fonts
    font_config = FontConfiguration()
    
    # Generate PDF
    html = HTML(string=html_content)
    css = CSS(string=css_content, font_config=font_config)
    
    if output_path:
        html.write_pdf(output_path, stylesheets=[css], font_config=font_config)
        with open(output_path, 'rb') as f:
            return f.read()
    else:
        pdf_bytes = html.write_pdf(stylesheets=[css], font_config=font_config)
        return pdf_bytes


def _generate_html_report(
    parcel_data: Dict[str, Any],
    envelope_data: Dict[str, Any],
    include_map: bool
) -> str:
    """Generate HTML content for the report"""
    
    # Extract data
    parcel_id = parcel_data.get('parcel_id', 'N/A')
    address = parcel_data.get('address', 'N/A')
    zoning_code = envelope_data.get('zoning_code', 'N/A')
    zoning_name = envelope_data.get('zoning_name', 'N/A')
    
    metrics = envelope_data.get('metrics', {})
    setbacks = envelope_data.get('setbacks_applied', {})
    constraints = envelope_data.get('constraints', [])
    warnings = envelope_data.get('warnings', [])
    
    # Format numbers
    parcel_area = f"{metrics.get('parcel_area_sqft', 0):,.1f}"
    buildable_area = f"{metrics.get('buildable_area_sqft', 0):,.1f}"
    max_floor_area = f"{metrics.get('max_floor_area_sqft', 0):,.1f}"
    max_height = f"{metrics.get('max_height_ft', 0):,.1f}"
    max_stories = metrics.get('max_stories', 0)
    achievable_stories = metrics.get('achievable_stories', 0)
    actual_far = f"{metrics.get('actual_far', 0):.2f}"
    lot_coverage = f"{metrics.get('lot_coverage_pct', 0):.1f}"
    
    # Generate timestamp
    report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    
    # Build HTML
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Zoning Envelope Report - {parcel_id}</title>
</head>
<body>
    <!-- Header -->
    <div class="header">
        <h1>Zoning Envelope Analysis Report</h1>
        <p class="subtitle">Professional Zoning Compliance Analysis</p>
    </div>
    
    <!-- Property Information -->
    <div class="section">
        <h2>Property Information</h2>
        <table class="info-table">
            <tr>
                <td class="label">Parcel ID:</td>
                <td class="value">{parcel_id}</td>
            </tr>
            <tr>
                <td class="label">Address:</td>
                <td class="value">{address}</td>
            </tr>
            <tr>
                <td class="label">Zoning District:</td>
                <td class="value">{zoning_code} - {zoning_name}</td>
            </tr>
            <tr>
                <td class="label">Parcel Area:</td>
                <td class="value">{parcel_area} sq ft</td>
            </tr>
            <tr>
                <td class="label">Report Date:</td>
                <td class="value">{report_date}</td>
            </tr>
        </table>
    </div>
    
    <!-- Buildable Envelope Summary -->
    <div class="section highlight">
        <h2>Buildable Envelope Summary</h2>
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-label">Buildable Area</div>
                <div class="metric-value">{buildable_area}</div>
                <div class="metric-unit">square feet</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Max Floor Area</div>
                <div class="metric-value">{max_floor_area}</div>
                <div class="metric-unit">square feet</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Max Height</div>
                <div class="metric-value">{max_height}</div>
                <div class="metric-unit">feet</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Max Stories</div>
                <div class="metric-value">{max_stories}</div>
                <div class="metric-unit">floors</div>
            </div>
        </div>
    </div>
    
    <!-- Development Metrics -->
    <div class="section">
        <h2>Development Metrics</h2>
        <table class="metrics-table">
            <tr>
                <td class="label">Achievable Stories:</td>
                <td class="value">{achievable_stories} floors</td>
            </tr>
            <tr>
                <td class="label">Floor Area Ratio (FAR):</td>
                <td class="value">{actual_far}</td>
            </tr>
            <tr>
                <td class="label">Lot Coverage:</td>
                <td class="value">{lot_coverage}%</td>
            </tr>
            <tr>
                <td class="label">Buildable vs. Total:</td>
                <td class="value">{lot_coverage}% of parcel area</td>
            </tr>
        </table>
    </div>
    
    <!-- Setback Requirements -->
    <div class="section">
        <h2>Setback Requirements</h2>
        <table class="setbacks-table">
            <thead>
                <tr>
                    <th>Side</th>
                    <th>Required Setback</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>Front</td>
                    <td>{setbacks.get('front', 0)} ft</td>
                </tr>
                <tr>
                    <td>Rear</td>
                    <td>{setbacks.get('rear', 0)} ft</td>
                </tr>
                <tr>
                    <td>Side</td>
                    <td>{setbacks.get('side', 0)} ft</td>
                </tr>
                <tr>
                    <td>Corner Side</td>
                    <td>{setbacks.get('corner_side', 'N/A')} ft</td>
                </tr>
            </tbody>
        </table>
    </div>
    
    <!-- Applied Constraints -->
    <div class="section">
        <h2>Applied Zoning Constraints</h2>
        <ul class="constraints-list">
"""
    
    for constraint in constraints:
        html += f"            <li>{constraint}</li>\n"
    
    html += """        </ul>
    </div>
"""
    
    # Add warnings section if there are any
    if warnings:
        html += """    
    <div class="section warnings">
        <h2>⚠️ Warnings & Considerations</h2>
        <ul class="warnings-list">
"""
        for warning in warnings:
            html += f"            <li>{warning}</li>\n"
        
        html += """        </ul>
    </div>
"""
    
    # Add notes section
    html += """
    <!-- Professional Notes -->
    <div class="section notes">
        <h2>Professional Notes</h2>
        <div class="note-content">
            <p><strong>Analysis Method:</strong> This report was generated using automated zoning analysis software that applies Detroit Zoning Ordinance requirements to the subject parcel.</p>
            
            <p><strong>Assumptions:</strong> This analysis assumes a rectangular lot with uniform setbacks. Actual buildable area may vary based on lot shape, topography, easements, and other site-specific conditions.</p>
            
            <p><strong>Recommendations:</strong> This report is intended for preliminary planning purposes. We recommend consulting with the City of Detroit Planning Department and a licensed architect or engineer before finalizing development plans.</p>
            
            <p><strong>Limitations:</strong> This analysis does not account for:
                • Environmental regulations and restrictions
                • Utility easements or right-of-ways
                • Historic district requirements
                • Overlay zone regulations
                • Special use permits or variances
            </p>
        </div>
    </div>
    
    <!-- Footer -->
    <div class="footer">
        <div class="footer-content">
            <p><strong>Zoning Envelope Copilot™</strong></p>
            <p>Professional Zoning Analysis Service</p>
            <p>Detroit, Michigan</p>
            <p class="disclaimer">This report is for preliminary planning purposes only. Always verify zoning requirements with the City of Detroit Planning Department before proceeding with development.</p>
        </div>
    </div>
</body>
</html>
"""
    
    return html


def _get_report_css() -> str:
    """Generate CSS styling for the report"""
    
    return """
@page {
    size: letter;
    margin: 0.75in;
    
    @bottom-center {
        content: "Page " counter(page) " of " counter(pages);
        font-size: 9pt;
        color: #666;
    }
}

body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #333;
}

.header {
    text-align: center;
    margin-bottom: 30px;
    padding-bottom: 20px;
    border-bottom: 3px solid #2563eb;
}

.header h1 {
    font-size: 24pt;
    margin: 0 0 10px 0;
    color: #1e40af;
}

.subtitle {
    font-size: 12pt;
    color: #666;
    margin: 0;
}

.section {
    margin-bottom: 25px;
    page-break-inside: avoid;
}

.section h2 {
    font-size: 16pt;
    color: #1e40af;
    margin: 0 0 15px 0;
    padding-bottom: 8px;
    border-bottom: 2px solid #e5e7eb;
}

.highlight {
    background: linear-gradient(to right, #eff6ff, #dbeafe);
    padding: 20px;
    border-radius: 8px;
    border-left: 4px solid #2563eb;
}

.info-table, .metrics-table {
    width: 100%;
    border-collapse: collapse;
}

.info-table td, .metrics-table td {
    padding: 8px 12px;
    border-bottom: 1px solid #e5e7eb;
}

.label {
    font-weight: 600;
    width: 40%;
    color: #4b5563;
}

.value {
    color: #111827;
}

.metrics-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 15px;
    margin-top: 15px;
}

.metric-card {
    text-align: center;
    padding: 15px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.metric-label {
    font-size: 9pt;
    color: #6b7280;
    margin-bottom: 8px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.metric-value {
    font-size: 20pt;
    font-weight: 700;
    color: #1e40af;
    margin-bottom: 4px;
}

.metric-unit {
    font-size: 8pt;
    color: #9ca3af;
}

.setbacks-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 10px;
}

.setbacks-table th {
    background: #f3f4f6;
    padding: 10px;
    text-align: left;
    font-weight: 600;
    border-bottom: 2px solid #d1d5db;
}

.setbacks-table td {
    padding: 8px 10px;
    border-bottom: 1px solid #e5e7eb;
}

.constraints-list, .warnings-list {
    margin: 10px 0;
    padding-left: 25px;
}

.constraints-list li, .warnings-list li {
    margin-bottom: 8px;
    line-height: 1.5;
}

.warnings {
    background: #fef3c7;
    padding: 15px;
    border-left: 4px solid #f59e0b;
    border-radius: 4px;
}

.warnings h2 {
    color: #92400e;
}

.warnings-list li {
    color: #78350f;
}

.notes {
    background: #f9fafb;
    padding: 15px;
    border-radius: 4px;
}

.note-content p {
    margin: 12px 0;
    font-size: 10pt;
    line-height: 1.5;
}

.note-content strong {
    color: #1f2937;
}

.footer {
    margin-top: 40px;
    padding-top: 20px;
    border-top: 2px solid #e5e7eb;
    text-align: center;
}

.footer-content p {
    margin: 5px 0;
    font-size: 9pt;
}

.disclaimer {
    margin-top: 15px;
    font-size: 8pt;
    color: #6b7280;
    font-style: italic;
}

/* Print optimization */
@media print {
    body {
        print-color-adjust: exact;
        -webkit-print-color-adjust: exact;
    }
}
"""


def generate_quick_summary(envelope_data: Dict[str, Any]) -> str:
    """
    Generate a quick text summary of the envelope analysis
    Useful for email notifications or quick reviews
    """
    metrics = envelope_data.get('metrics', {})
    
    summary = f"""
ZONING ENVELOPE ANALYSIS SUMMARY
=================================

Property: {envelope_data.get('address', 'N/A')}
Parcel ID: {envelope_data.get('parcel_id', 'N/A')}
Zoning: {envelope_data.get('zoning_code', 'N/A')} - {envelope_data.get('zoning_name', 'N/A')}

BUILDABLE ENVELOPE:
• Parcel Area: {metrics.get('parcel_area_sqft', 0):,.1f} sq ft
• Buildable Area: {metrics.get('buildable_area_sqft', 0):,.1f} sq ft
• Max Floor Area: {metrics.get('max_floor_area_sqft', 0):,.1f} sq ft
• Max Height: {metrics.get('max_height_ft', 0):,.1f} feet
• Max Stories: {metrics.get('max_stories', 0)} floors
• Achievable Stories: {metrics.get('achievable_stories', 0)} floors
• Floor Area Ratio: {metrics.get('actual_far', 0):.2f}
• Lot Coverage: {metrics.get('lot_coverage_pct', 0):.1f}%

SETBACKS:
• Front: {envelope_data.get('setbacks_applied', {}).get('front', 0)} ft
• Rear: {envelope_data.get('setbacks_applied', {}).get('rear', 0)} ft
• Side: {envelope_data.get('setbacks_applied', {}).get('side', 0)} ft

Report generated by Zoning Envelope Copilot™
"""
    
    if envelope_data.get('warnings'):
        summary += "\nWARNINGS:\n"
        for warning in envelope_data['warnings']:
            summary += f"⚠️  {warning}\n"
    
    return summary

