"""
Generic Criteria Evaluation Engine

A reusable engine for evaluating complex criteria against data records.
Supports nested logical operators (and/or/not) and various comparison operators.

Example usage:
    from criteria_engine import CriteriaEvaluator
    
    evaluator = CriteriaEvaluator()
    
    criteria = {
        "lead_status": {"not_in": ["Disqualified", "Archived"]},
        "or": [
            {"email": {"is_empty": True}},
            {"email_opt_out": True}
        ],
        "phone": {"is_not_empty": True}
    }
    
    lead_data = {
        "lead_status": "New",
        "email": "",
        "phone": "(555) 123-4567",
        "email_opt_out": False
    }
    
    result = evaluator.evaluate(criteria, lead_data)
    
    print(result.matched)  # True
    print(result.evaluation_details)  # Detailed breakdown
"""

from .evaluator import CriteriaEvaluator, evaluate_criteria
from .models import Criteria, EvaluationResult, FieldEvaluation
from .operators import get_supported_operators, is_valid_operator
from .exceptions import (
    CriteriaEvaluationError,
    InvalidCriteriaError,
    InvalidOperatorError,
    InvalidDataError,
    EvaluationError
)

__version__ = '1.0.0'

__all__ = [
    # Main evaluator
    'CriteriaEvaluator',
    'evaluate_criteria',
    
    # Models
    'Criteria',
    'EvaluationResult',
    'FieldEvaluation',
    
    # Utilities
    'get_supported_operators',
    'is_valid_operator',
    
    # Exceptions
    'CriteriaEvaluationError',
    'InvalidCriteriaError',
    'InvalidOperatorError',
    'InvalidDataError',
    'EvaluationError',
]
