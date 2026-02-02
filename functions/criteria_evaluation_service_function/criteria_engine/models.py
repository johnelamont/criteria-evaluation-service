"""
Data models for criteria evaluation.
"""
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class FieldEvaluation:
    """Result of evaluating a single field condition."""
    field_name: str
    operator: str
    expected_value: Any
    actual_value: Any
    matched: bool
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'field_name': self.field_name,
            'operator': self.operator,
            'expected_value': self.expected_value,
            'actual_value': self.actual_value,
            'matched': self.matched,
            'error': self.error
        }


@dataclass
class EvaluationResult:
    """Complete result of criteria evaluation."""
    matched: bool
    evaluation_details: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'matched': self.matched,
            'evaluation_details': self.evaluation_details,
            'errors': self.errors
        }
    
    def add_error(self, error: str) -> None:
        """Add an error message."""
        self.errors.append(error)
    
    def add_field_evaluation(self, field_name: str, evaluation: FieldEvaluation) -> None:
        """Add a field evaluation result."""
        self.evaluation_details[field_name] = evaluation.to_dict()


@dataclass
class Criteria:
    """
    Represents evaluation criteria.
    Can be a simple field condition or complex nested logic (and/or/not).
    """
    raw_criteria: Dict[str, Any]
    
    def __post_init__(self):
        """Validate criteria structure after initialization."""
        if not isinstance(self.raw_criteria, dict):
            raise ValueError("Criteria must be a dictionary")
    
    def is_logical_operator(self) -> bool:
        """Check if this criteria is a logical operator (and/or/not)."""
        logical_ops = {'and', 'or', 'not'}
        return any(op in self.raw_criteria for op in logical_ops)
    
    def get_logical_operator(self) -> Optional[str]:
        """Get the logical operator if present."""
        logical_ops = {'and', 'or', 'not'}
        for op in logical_ops:
            if op in self.raw_criteria:
                return op
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return self.raw_criteria
