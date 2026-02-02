"""
Operator implementations for criteria evaluation.

Supports:
- Comparison operators: equals, not_equals, in, not_in, greater_than, less_than, etc.
- Existence operators: is_empty, is_not_empty
- String operators: contains, not_contains, starts_with, ends_with
- Logical operators: and, or, not (handled in evaluator)
"""
from typing import Any, Callable, Dict
from .exceptions import InvalidOperatorError


def is_empty_value(value: Any) -> bool:
    """Check if a value is considered empty (None or empty string)."""
    return value is None or value == ""


def is_not_empty_value(value: Any) -> bool:
    """Check if a value is not empty."""
    return not is_empty_value(value)


# Comparison Operators
def operator_equals(actual: Any, expected: Any) -> bool:
    """Exact match."""
    return actual == expected


def operator_not_equals(actual: Any, expected: Any) -> bool:
    """Not equal."""
    return actual != expected


def operator_in(actual: Any, expected: list) -> bool:
    """Value is in list."""
    if not isinstance(expected, list):
        raise ValueError("'in' operator requires a list")
    return actual in expected


def operator_not_in(actual: Any, expected: list) -> bool:
    """Value is not in list."""
    if not isinstance(expected, list):
        raise ValueError("'not_in' operator requires a list")
    return actual not in expected


def operator_greater_than(actual: Any, expected: Any) -> bool:
    """Numeric comparison: greater than."""
    try:
        return float(actual) > float(expected)
    except (ValueError, TypeError):
        return False


def operator_less_than(actual: Any, expected: Any) -> bool:
    """Numeric comparison: less than."""
    try:
        return float(actual) < float(expected)
    except (ValueError, TypeError):
        return False


def operator_greater_than_or_equal(actual: Any, expected: Any) -> bool:
    """Numeric comparison: greater than or equal."""
    try:
        return float(actual) >= float(expected)
    except (ValueError, TypeError):
        return False


def operator_less_than_or_equal(actual: Any, expected: Any) -> bool:
    """Numeric comparison: less than or equal."""
    try:
        return float(actual) <= float(expected)
    except (ValueError, TypeError):
        return False


# String Operators
def operator_contains(actual: Any, expected: str) -> bool:
    """String contains substring."""
    if actual is None:
        return False
    return str(expected) in str(actual)


def operator_not_contains(actual: Any, expected: str) -> bool:
    """String doesn't contain substring."""
    if actual is None:
        return True
    return str(expected) not in str(actual)


def operator_starts_with(actual: Any, expected: str) -> bool:
    """String starts with prefix."""
    if actual is None:
        return False
    return str(actual).startswith(str(expected))


def operator_ends_with(actual: Any, expected: str) -> bool:
    """String ends with suffix."""
    if actual is None:
        return False
    return str(actual).endswith(str(expected))


# Existence Operators
def operator_is_empty(actual: Any, expected: bool) -> bool:
    """Field is empty (None or empty string)."""
    if expected:
        return is_empty_value(actual)
    else:
        return is_not_empty_value(actual)


def operator_is_not_empty(actual: Any, expected: bool) -> bool:
    """Field is not empty."""
    if expected:
        return is_not_empty_value(actual)
    else:
        return is_empty_value(actual)


# Operator Registry
# Maps operator names to their implementation functions
OPERATORS: Dict[str, Callable[[Any, Any], bool]] = {
    # Comparison
    'equals': operator_equals,
    'not_equals': operator_not_equals,
    'in': operator_in,
    'not_in': operator_not_in,
    'greater_than': operator_greater_than,
    'less_than': operator_less_than,
    'greater_than_or_equal': operator_greater_than_or_equal,
    'less_than_or_equal': operator_less_than_or_equal,
    
    # String
    'contains': operator_contains,
    'not_contains': operator_not_contains,
    'starts_with': operator_starts_with,
    'ends_with': operator_ends_with,
    
    # Existence
    'is_empty': operator_is_empty,
    'is_not_empty': operator_is_not_empty,
}


def get_operator(operator_name: str) -> Callable[[Any, Any], bool]:
    """
    Get operator function by name.
    
    Args:
        operator_name: Name of the operator (e.g., 'equals', 'greater_than')
    
    Returns:
        Operator function
    
    Raises:
        InvalidOperatorError: If operator name is not recognized
    """
    if operator_name not in OPERATORS:
        raise InvalidOperatorError(
            f"Unknown operator: '{operator_name}'. "
            f"Supported operators: {', '.join(OPERATORS.keys())}"
        )
    return OPERATORS[operator_name]


def is_valid_operator(operator_name: str) -> bool:
    """Check if an operator name is valid."""
    return operator_name in OPERATORS


def get_supported_operators() -> list:
    """Get list of all supported operator names."""
    return list(OPERATORS.keys())
