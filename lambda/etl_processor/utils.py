"""
Utility functions for ETL data processing.
"""
import re
from typing import Dict, List, Any
from datetime import datetime


def validate_csv_structure(fieldnames: List[str]) -> None:
    """
    Validate CSV has required structure.
    
    Args:
        fieldnames: List of CSV column names
        
    Raises:
        ValueError: If validation fails
    """
    if not fieldnames:
        raise ValueError("CSV must have at least one column")
    
    # Check for duplicate columns
    if len(fieldnames) != len(set(fieldnames)):
        raise ValueError("CSV contains duplicate column names")
    
    # Check for empty column names
    if any(not name or not name.strip() for name in fieldnames):
        raise ValueError("CSV contains empty column names")


def clean_row(row: Dict[str, str]) -> Dict[str, str]:
    """
    Clean and transform a single CSV row.
    
    Args:
        row: Dictionary representing a CSV row
        
    Returns:
        Cleaned row dictionary
    """
    cleaned = {}
    
    for key, value in row.items():
        # Strip whitespace
        clean_key = key.strip()
        clean_value = value.strip() if value else ""
        
        # Convert empty strings to None representation
        if not clean_value or clean_value.lower() in ['null', 'none', 'n/a', 'na']:
            clean_value = ""
        
        # Normalize whitespace
        clean_value = re.sub(r'\s+', ' ', clean_value)
        
        cleaned[clean_key] = clean_value
    
    return cleaned


def generate_metadata(stats: Dict[str, Any]) -> Dict[str, str]:
    """
    Generate metadata for processed file.
    
    Args:
        stats: Processing statistics
        
    Returns:
        Metadata dictionary
    """
    return {
        'processed_at': datetime.utcnow().isoformat(),
        'rows_processed': str(stats.get('rows_processed', 0)),
        'rows_skipped': str(stats.get('rows_skipped', 0)),
        'etl_version': '1.0.0'
    }
