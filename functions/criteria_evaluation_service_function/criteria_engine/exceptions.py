"""
Custom exceptions for the criteria evaluation engine.
"""


class CriteriaEvaluationError(Exception):
    """Base exception for all criteria evaluation errors."""
    pass


class InvalidCriteriaError(CriteriaEvaluationError):
    """Raised when criteria format is invalid."""
    pass


class InvalidOperatorError(CriteriaEvaluationError):
    """Raised when an unknown operator is used."""
    pass


class InvalidDataError(CriteriaEvaluationError):
    """Raised when input data is invalid or missing required fields."""
    pass


class EvaluationError(CriteriaEvaluationError):
    """Raised when evaluation fails during processing."""
    pass
