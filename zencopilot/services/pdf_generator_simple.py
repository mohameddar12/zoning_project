"""
Simple PDF Report Generator using ReportLab (no system dependencies needed)
This is a fallback that works immediately without WeasyPrint setup
"""
from datetime import datetime
from typing import Dict, Any
from io import BytesIO

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


def generate_envelope_report_simple(
    parcel_data: Dict[str, Any],
    envelope_data: Dict[str, Any]
) -> bytes:
    """
    Generate a PDF report using ReportLab (fast, no system dependencies)
    
    Args:
        parcel_data: Parcel information
        envelope_data: Envelope calculation results
    
    Returns:
        PDF file as bytes
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=12,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#1e40af'),
        spaceBefore=12,
        spaceAfter=10
    )
    
    # Extract data
    parcel_id = parcel_data.get('parcel_id', 'N/A')
    address = parcel_data.get('address', 'N/A')
    zoning_code = envelope_data.get('zoning_code', 'N/A')
    zoning_name = envelope_data.get('zoning_name', 'N/A')
    
    metrics = envelope_data.get('metrics', {})
    setbacks = envelope_data.get('setbacks_applied', {})
    constraints = envelope_data.get('constraints', [])
    warnings = envelope_data.get('warnings', [])
    
    report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    
    # Title
    elements.append(Paragraph("Zoning Envelope Analysis Report", title_style))
    elements.append(Paragraph("Professional Zoning Compliance Analysis", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Property Information
    elements.append(Paragraph("Property Information", heading_style))
    
    # Build property data rows
    property_data = [
        ['Parcel ID:', parcel_id],
        ['Address:', address],
        ['Zoning District:', f"{zoning_code} - {zoning_name}"],
        ['Lot Size:', f"{metrics.get('parcel_area_sqft', 0):,.1f} sq ft"],
    ]
    
    # Add floor area if available
    total_floor_area = metrics.get('total_floor_area')
    if total_floor_area and total_floor_area > 0:
        property_data.append(['Total Floor Area:', f"{total_floor_area:,.1f} sq ft (existing building)"])
    
    property_data.append(['Report Date:', report_date])
    
    property_table = Table(property_data, colWidths=[2*inch, 4.5*inch])
    property_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#4b5563')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#111827')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
    ]))
    elements.append(property_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Buildable Envelope Summary
    elements.append(Paragraph("Buildable Envelope Summary", heading_style))
    
    metrics_data = [
        ['Metric', 'Value'],
        ['Buildable Area', f"{metrics.get('buildable_area_sqft', 0):,.1f} sq ft"],
        ['Max Floor Area', f"{metrics.get('max_floor_area_sqft', 0):,.1f} sq ft"],
        ['Max Height', f"{metrics.get('max_height_ft', 0):,.1f} feet"],
        ['Max Stories', f"{metrics.get('max_stories', 0)} floors"],
        ['Achievable Stories', f"{metrics.get('achievable_stories', 0)} floors"],
        ['Floor Area Ratio (FAR)', f"{metrics.get('actual_far', 0):.2f}"],
        ['Lot Coverage', f"{metrics.get('lot_coverage_pct', 0):.1f}%"],
    ]
    
    metrics_table = Table(metrics_data, colWidths=[3*inch, 3.5*inch])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f3f4f6')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#111827')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')])
    ]))
    elements.append(metrics_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Setback Requirements
    elements.append(Paragraph("Setback Requirements", heading_style))
    
    setback_data = [
        ['Side', 'Required Setback'],
        ['Front', f"{setbacks.get('front', 0)} ft"],
        ['Rear', f"{setbacks.get('rear', 0)} ft"],
        ['Side', f"{setbacks.get('side', 0)} ft"],
        ['Corner Side', f"{setbacks.get('corner_side', 'N/A')} ft"],
    ]
    
    setback_table = Table(setback_data, colWidths=[3*inch, 3.5*inch])
    setback_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f3f4f6')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
    ]))
    elements.append(setback_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Applied Constraints
    elements.append(Paragraph("Applied Zoning Constraints", heading_style))
    for constraint in constraints:
        elements.append(Paragraph(f"• {constraint}", styles['Normal']))
        elements.append(Spacer(1, 0.1*inch))
    
    # Warnings
    if warnings:
        elements.append(Spacer(1, 0.2*inch))
        warning_style = ParagraphStyle(
            'Warning',
            parent=styles['Normal'],
            textColor=colors.HexColor('#92400e'),
            backColor=colors.HexColor('#fef3c7'),
            leftIndent=10,
            rightIndent=10,
            spaceBefore=5,
            spaceAfter=5
        )
        elements.append(Paragraph("⚠️ Warnings & Considerations", heading_style))
        for warning in warnings:
            elements.append(Paragraph(f"• {warning}", warning_style))
            elements.append(Spacer(1, 0.1*inch))
    
    # Professional Notes
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph("Professional Notes", heading_style))
    
    notes = [
        "<b>Analysis Method:</b> This report was generated using automated zoning analysis software that applies Detroit Zoning Ordinance requirements to the subject parcel.",
        "<b>Assumptions:</b> This analysis assumes a rectangular lot with uniform setbacks. Actual buildable area may vary based on lot shape, topography, easements, and other site-specific conditions.",
        "<b>Recommendations:</b> This report is intended for preliminary planning purposes. We recommend consulting with the City of Detroit Planning Department and a licensed architect or engineer before finalizing development plans.",
        "<b>Limitations:</b> This analysis does not account for: environmental regulations, utility easements, historic district requirements, overlay zone regulations, or special use permits."
    ]
    
    for note in notes:
        elements.append(Paragraph(note, styles['Normal']))
        elements.append(Spacer(1, 0.15*inch))
    
    # Footer
    elements.append(Spacer(1, 0.4*inch))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#666666'),
        alignment=TA_CENTER
    )
    elements.append(Paragraph("<b>Zoning Envelope Copilot™</b>", footer_style))
    elements.append(Paragraph("Professional Zoning Analysis Service • Detroit, Michigan", footer_style))
    elements.append(Spacer(1, 0.1*inch))
    
    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#999999'),
        alignment=TA_CENTER,
        fontName='Helvetica-Oblique'
    )
    elements.append(Paragraph(
        "This report is for preliminary planning purposes only. Always verify zoning requirements with the City of Detroit Planning Department.",
        disclaimer_style
    ))
    
    # Build PDF
    doc.build(elements)
    
    # Get the value of the BytesIO buffer and return it
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return pdf_bytes

