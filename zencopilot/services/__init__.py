"""
Business logic and services
"""
# Using simple PDF generator (no system dependencies needed)
from services.pdf_generator_simple import generate_envelope_report_simple

__all__ = [
    "generate_envelope_report_simple",
]
