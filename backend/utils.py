"""
Utility functions for the application.
"""
import json
from typing import Dict, Any


def validate_json_structure(data: Dict[str, Any]) -> bool:
    """
    Validate that the analysis result has the correct structure.
    
    Args:
        data: Dictionary to validate
        
    Returns:
        True if valid, False otherwise
    """
    required_fields = ['summary', 'type', 'priority_score', 'suggested_labels', 'potential_impact', 'recommended_action']
    
    for field in required_fields:
        if field not in data:
            return False
    
    # Check types
    if not isinstance(data['summary'], str):
        return False
    if not isinstance(data['type'], str):
        return False
    if not isinstance(data['priority_score'], str):
        return False
    if not isinstance(data['suggested_labels'], list):
        return False
    if not isinstance(data['potential_impact'], str):
        return False
    
    return True


def format_error_response(message: str, status_code: int = 400) -> tuple:
    """
    Format an error response for Flask.
    
    Args:
        message: Error message
        status_code: HTTP status code
        
    Returns:
        Tuple of (response_dict, status_code)
    """
    return {'error': message}, status_code


def format_success_response(data: Dict[str, Any]) -> tuple:
    """
    Format a success response for Flask.
    
    Args:
        data: Response data dictionary
        
    Returns:
        Tuple of (response_dict, status_code)
    """
    return data, 200



