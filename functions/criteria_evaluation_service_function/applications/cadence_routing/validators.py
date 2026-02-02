"""
Input validation for cadence routing requests.
"""
from typing import Any, Dict, List, Tuple


def validate_routing_request(data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate routing request payload.
    
    Args:
        data: Request JSON data
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check required fields
    if 'lead_data' not in data:
        return False, "Missing required field: 'lead_data'"
    
    if 'configs' not in data:
        return False, "Missing required field: 'configs'"
    
    # Validate lead_data
    if not isinstance(data['lead_data'], dict):
        return False, "'lead_data' must be a dictionary"
    
    if not data['lead_data']:
        return False, "'lead_data' cannot be empty"
    
    # Validate configs
    if not isinstance(data['configs'], list):
        return False, "'configs' must be a list"
    
    if not data['configs']:
        return False, "'configs' cannot be empty - no routing configurations provided"
    
    # Validate completed_cadences (optional)
    if 'completed_cadences' in data:
        if not isinstance(data['completed_cadences'], list):
            return False, "'completed_cadences' must be a list"
    
    return True, ""


def validate_validation_request(data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate criteria validation request payload.
    
    Args:
        data: Request JSON data
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check required fields
    if 'data' not in data:
        return False, "Missing required field: 'data'"
    
    if 'criteria' not in data:
        return False, "Missing required field: 'criteria'"
    
    # Validate data
    if not isinstance(data['data'], dict):
        return False, "'data' must be a dictionary"
    
    # Validate criteria
    if not isinstance(data['criteria'], dict):
        return False, "'criteria' must be a dictionary"
    
    if not data['criteria']:
        return False, "'criteria' cannot be empty"
    
    return True, ""


def validate_config(config: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate a single configuration record.
    
    Args:
        config: Configuration dictionary
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = [
        'Configuration_Name',
        'Application_Type',
        'Eligibility_Criteria_JSON',
        'Result_Value'
    ]
    
    for field in required_fields:
        if field not in config:
            return False, f"Configuration missing required field: '{field}'"
        
        if not config[field]:
            return False, f"Configuration field '{field}' cannot be empty"
    
    # Validate Eligibility_Criteria_JSON is a dict or valid JSON string
    criteria = config['Eligibility_Criteria_JSON']
    if not isinstance(criteria, (dict, str)):
        return False, "'Eligibility_Criteria_JSON' must be a dictionary or JSON string"
    
    return True, ""


def sanitize_lead_data(lead_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sanitize lead data for evaluation.
    
    Handles common Zoho data quirks:
    - Converts null to None
    - Normalizes boolean values
    - Strips whitespace from strings
    
    Args:
        lead_data: Raw lead data from Zoho
    
    Returns:
        Sanitized lead data
    """
    sanitized = {}
    
    for key, value in lead_data.items():
        # Handle null/None
        if value == "null" or value == "None":
            sanitized[key] = None
        # Handle booleans
        elif isinstance(value, str) and value.lower() in ['true', 'false']:
            sanitized[key] = value.lower() == 'true'
        # Strip whitespace from strings
        elif isinstance(value, str):
            sanitized[key] = value.strip()
        else:
            sanitized[key] = value
    
    return sanitized
