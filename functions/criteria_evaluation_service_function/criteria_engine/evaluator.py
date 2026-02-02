"""
Core criteria evaluation engine.

Evaluates complex nested criteria against data records.
Supports logical operators (and/or/not) and all comparison/existence/string operators.
"""
from typing import Any, Dict, List
from .models import Criteria, EvaluationResult, FieldEvaluation
from .operators import get_operator, is_valid_operator
from .exceptions import (
    InvalidCriteriaError,
    InvalidOperatorError,
    EvaluationError
)


class CriteriaEvaluator:
    """
    Generic criteria evaluation engine.
    
    Evaluates any criteria object against any data object.
    Handles nested logical operators and complex conditions.
    """
    
    def __init__(self):
        """Initialize the evaluator."""
        self.logical_operators = {'and', 'or', 'not'}
    
    def evaluate(self, criteria: Dict[str, Any], data: Dict[str, Any]) -> EvaluationResult:
        """
        Evaluate criteria against data.
        
        Args:
            criteria: Criteria object (can contain nested and/or/not logic)
            data: Data object to evaluate (e.g., lead record)
        
        Returns:
            EvaluationResult with matched status and details
        
        Example:
            criteria = {
                "lead_status": {"not_in": ["Inbound Request"]},
                "phone": {"is_not_empty": True}
            }
            data = {"lead_status": "New", "phone": "(555) 123-4567"}
            result = evaluator.evaluate(criteria, data)
            # result.matched = True
        """
        result = EvaluationResult(matched=True)
        
        try:
            matched = self._evaluate_criteria(criteria, data, result)
            result.matched = matched
        except Exception as e:
            result.matched = False
            result.add_error(f"Evaluation error: {str(e)}")
        
        return result
    
    def _evaluate_criteria(
        self, 
        criteria: Dict[str, Any], 
        data: Dict[str, Any],
        result: EvaluationResult
    ) -> bool:
        """
        Recursively evaluate criteria.
        
        Handles:
        - Logical operators (and/or/not)
        - Field conditions
        - Nested combinations
        """
        # Handle logical operators
        if 'and' in criteria:
            return self._evaluate_and(criteria['and'], data, result)
        
        if 'or' in criteria:
            return self._evaluate_or(criteria['or'], data, result)
        
        if 'not' in criteria:
            return self._evaluate_not(criteria['not'], data, result)
        
        # Handle field conditions
        all_matched = True
        for field_name, condition in criteria.items():
            field_matched = self._evaluate_field(field_name, condition, data, result)
            if not field_matched:
                all_matched = False
        
        return all_matched
    
    def _evaluate_and(
        self, 
        conditions: List[Dict[str, Any]], 
        data: Dict[str, Any],
        result: EvaluationResult
    ) -> bool:
        """
        Evaluate AND logic: all conditions must be true.
        
        Example:
            {
                "and": [
                    {"email": {"is_not_empty": True}},
                    {"phone": {"is_not_empty": True}}
                ]
            }
        """
        if not isinstance(conditions, list):
            raise InvalidCriteriaError("'and' operator requires a list of conditions")
        
        for condition in conditions:
            if not self._evaluate_criteria(condition, data, result):
                return False
        
        return True
    
    def _evaluate_or(
        self, 
        conditions: List[Dict[str, Any]], 
        data: Dict[str, Any],
        result: EvaluationResult
    ) -> bool:
        """
        Evaluate OR logic: at least one condition must be true.
        
        Example:
            {
                "or": [
                    {"email": {"is_empty": True}},
                    {"email_opt_out": True}
                ]
            }
        """
        if not isinstance(conditions, list):
            raise InvalidCriteriaError("'or' operator requires a list of conditions")
        
        for condition in conditions:
            if self._evaluate_criteria(condition, data, result):
                return True
        
        return False
    
    def _evaluate_not(
        self, 
        condition: Dict[str, Any], 
        data: Dict[str, Any],
        result: EvaluationResult
    ) -> bool:
        """
        Evaluate NOT logic: negates the condition result.
        
        Example:
            {
                "not": {
                    "lead_status": {"equals": "Disqualified"}
                }
            }
        """
        return not self._evaluate_criteria(condition, data, result)
    
    def _evaluate_field(
        self,
        field_name: str,
        condition: Any,
        data: Dict[str, Any],
        result: EvaluationResult
    ) -> bool:
        """
        Evaluate a single field condition.
        
        Args:
            field_name: Name of the field to evaluate
            condition: Condition object (can be value or operator dict)
            data: Data object
            result: EvaluationResult to populate
        
        Returns:
            True if condition matches, False otherwise
        """
        # Get actual value from data
        actual_value = data.get(field_name)
        
        # Handle direct value comparison
        if not isinstance(condition, dict):
            matched = actual_value == condition
            evaluation = FieldEvaluation(
                field_name=field_name,
                operator='equals',
                expected_value=condition,
                actual_value=actual_value,
                matched=matched
            )
            result.add_field_evaluation(field_name, evaluation)
            return matched
        
        # Handle nested logical operators in field condition
        if any(op in condition for op in self.logical_operators):
            return self._evaluate_criteria(condition, data, result)
        
        # Handle operator-based condition
        return self._evaluate_operators(field_name, condition, actual_value, result)
    
    def _evaluate_operators(
        self,
        field_name: str,
        condition: Dict[str, Any],
        actual_value: Any,
        result: EvaluationResult
    ) -> bool:
        """
        Evaluate operators in a field condition.
        
        Example condition:
            {"greater_than": 100}
            {"not_in": ["value1", "value2"]}
        """
        all_matched = True
        
        for operator_name, expected_value in condition.items():
            try:
                # Get operator function
                operator_func = get_operator(operator_name)
                
                # Execute operator
                matched = operator_func(actual_value, expected_value)
                
                # Record evaluation
                evaluation = FieldEvaluation(
                    field_name=field_name,
                    operator=operator_name,
                    expected_value=expected_value,
                    actual_value=actual_value,
                    matched=matched
                )
                result.add_field_evaluation(f"{field_name}.{operator_name}", evaluation)
                
                if not matched:
                    all_matched = False
                    
            except InvalidOperatorError as e:
                evaluation = FieldEvaluation(
                    field_name=field_name,
                    operator=operator_name,
                    expected_value=expected_value,
                    actual_value=actual_value,
                    matched=False,
                    error=str(e)
                )
                result.add_field_evaluation(f"{field_name}.{operator_name}", evaluation)
                result.add_error(str(e))
                all_matched = False
            
            except Exception as e:
                evaluation = FieldEvaluation(
                    field_name=field_name,
                    operator=operator_name,
                    expected_value=expected_value,
                    actual_value=actual_value,
                    matched=False,
                    error=f"Evaluation error: {str(e)}"
                )
                result.add_field_evaluation(f"{field_name}.{operator_name}", evaluation)
                result.add_error(f"Error evaluating {field_name}.{operator_name}: {str(e)}")
                all_matched = False
        
        return all_matched


def evaluate_criteria(criteria: Dict[str, Any], data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function for evaluating criteria.
    
    Args:
        criteria: Criteria dictionary
        data: Data dictionary
    
    Returns:
        Dictionary with evaluation results
    """
    evaluator = CriteriaEvaluator()
    result = evaluator.evaluate(criteria, data)
    return result.to_dict()
