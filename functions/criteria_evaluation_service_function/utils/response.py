"""
Utility functions for API responses.
"""
from flask import jsonify, make_response
from typing import Any, Dict, Tuple


def success_response(data: Dict[str, Any], status_code: int = 200) -> Tuple[Any, int]:
    """
    Create a successful JSON response.
    
    Args:
        data: Response data dictionary
        status_code: HTTP status code (default: 200)
    
    Returns:
        Flask response tuple (response, status_code)
    """
    response = make_response(jsonify(data), status_code)
    response.headers['Content-Type'] = 'application/json'
    return response, status_code


def error_response(
    error: str, 
    details: str = None, 
    status_code: int = 400
) -> Tuple[Any, int]:
    """
    Create an error JSON response.
    
    Args:
        error: Error message
        details: Additional error details (optional)
        status_code: HTTP status code (default: 400)
    
    Returns:
        Flask response tuple (response, status_code)
    """
    response_data = {'error': error}
    
    if details:
        response_data['details'] = details
    
    response = make_response(jsonify(response_data), status_code)
    response.headers['Content-Type'] = 'application/json'
    return response, status_code


def validation_error_response(message: str) -> Tuple[Any, int]:
    """
    Create a validation error response (400).
    
    Args:
        message: Validation error message
    
    Returns:
        Flask response tuple (response, status_code)
    """
    return error_response(
        error="Validation Error",
        details=message,
        status_code=400
    )


def not_found_response(message: str = "Resource not found") -> Tuple[Any, int]:
    """
    Create a not found error response (404).
    
    Args:
        message: Not found message
    
    Returns:
        Flask response tuple (response, status_code)
    """
    return error_response(
        error="Not Found",
        details=message,
        status_code=404
    )


def server_error_response(message: str = "Internal server error") -> Tuple[Any, int]:
    """
    Create a server error response (500).
    
    Args:
        message: Error message
    
    Returns:
        Flask response tuple (response, status_code)
    """
    return error_response(
        error="Internal Server Error",
        details=message,
        status_code=500
    )
