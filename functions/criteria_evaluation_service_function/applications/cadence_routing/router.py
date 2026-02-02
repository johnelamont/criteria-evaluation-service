"""
Cadence Router - Main routing logic.

Uses the generic CriteriaEvaluator to find matching cadences.
Applies business rules (history, priority, repeatability).
"""
from typing import List, Optional
import time

from criteria_engine import CriteriaEvaluator
from .models import CadenceConfig, RoutingRequest, RoutingResult
from .validators import sanitize_lead_data


class CadenceRouter:
    """
    Routes leads to appropriate cadences based on configurable criteria.
    
    Uses the generic CriteriaEvaluator to evaluate eligibility,
    then applies cadence-specific business rules.
    """
    
    def __init__(self):
        """Initialize the router."""
        self.evaluator = CriteriaEvaluator()
    
    def route(self, request: RoutingRequest) -> RoutingResult:
        """
        Find the next eligible cadence for a lead.
        
        Args:
            request: RoutingRequest with lead data, configs, and completed cadences
        
        Returns:
            RoutingResult with selected cadence or failure reason
        
        Algorithm:
            1. Parse and sort configs by priority
            2. Sanitize lead data
            3. For each config (in priority order):
               a. Skip if non-repeatable and already completed
               b. Evaluate criteria against lead data
               c. If matches, return this config
            4. If no matches, return failure result
        """
        start_time = time.time()
        
        # Parse configs
        configs = request.get_parsed_configs()
        
        if not configs:
            return RoutingResult.failure_result(
                reason="No valid configurations found - unable to parse any configs",
                evaluated_count=0,
                execution_time_ms=(time.time() - start_time) * 1000
            )
        
        # Sort by priority (lower number = higher priority)
        configs.sort(key=lambda c: c.priority)
        
        # Sanitize lead data
        lead_data = sanitize_lead_data(request.lead_data)
        
        # Track evaluation
        evaluated_count = 0
        
        # Evaluate each config
        for config in configs:
            evaluated_count += 1
            
            # Skip if non-repeatable and already completed
            if not config.is_repeatable and config.configuration_name in request.completed_cadences:
                continue
            
            # Evaluate criteria
            try:
                result = self.evaluator.evaluate(
                    config.eligibility_criteria_json,
                    lead_data
                )
                
                if result.matched:
                    # Found a match!
                    execution_time_ms = (time.time() - start_time) * 1000
                    
                    return RoutingResult.success_result(
                        config=config,
                        matched_criteria=config.eligibility_criteria_json,
                        evaluated_count=evaluated_count,
                        execution_time_ms=execution_time_ms
                    )
            
            except Exception as e:
                # Log error but continue with other configs
                print(f"Error evaluating config '{config.configuration_name}': {e}")
                continue
        
        # No matches found
        execution_time_ms = (time.time() - start_time) * 1000
        
        return RoutingResult.failure_result(
            reason=self._get_failure_reason(configs, request.completed_cadences),
            evaluated_count=evaluated_count,
            execution_time_ms=execution_time_ms
        )
    
    def _get_failure_reason(
        self, 
        configs: List[CadenceConfig], 
        completed_cadences: List[str]
    ) -> str:
        """
        Generate a descriptive failure reason.
        
        Args:
            configs: All evaluated configs
            completed_cadences: List of completed cadence names
        
        Returns:
            Human-readable failure reason
        """
        if not configs:
            return "No active cadence routing configurations available"
        
        # Check if all configs were completed
        active_configs = [c for c in configs if not c.is_repeatable]
        completed_active = [c for c in active_configs if c.configuration_name in completed_cadences]
        
        if active_configs and len(completed_active) == len(active_configs):
            return (
                f"All cadences exhausted - Lead has completed all {len(active_configs)} "
                f"available non-repeatable cadences"
            )
        
        # Check if lead doesn't match any criteria
        profiles = set(c.application_context for c in configs if c.application_context)
        
        if profiles:
            profile_str = ", ".join(profiles)
            return (
                f"No eligible cadences found - Lead data does not match criteria for any "
                f"active cadence profiles ({profile_str})"
            )
        
        return "No eligible cadences found - Lead data does not match any active cadence criteria"
    
    def validate_criteria(self, criteria: dict, data: dict) -> dict:
        """
        Validate criteria against data (for testing).
        
        Args:
            criteria: Criteria to test
            data: Data to test against
        
        Returns:
            Evaluation result dictionary
        """
        # Sanitize data
        sanitized_data = sanitize_lead_data(data)
        
        # Evaluate
        result = self.evaluator.evaluate(criteria, sanitized_data)
        
        return result.to_dict()


def route_cadence(
    lead_data: dict,
    configs: List[dict],
    completed_cadences: List[str] = None
) -> dict:
    """
    Convenience function for routing a cadence.
    
    Args:
        lead_data: Lead/Contact data dictionary
        configs: List of cadence configuration dictionaries
        completed_cadences: List of completed cadence names
    
    Returns:
        Routing result dictionary
    """
    request = RoutingRequest(
        lead_data=lead_data,
        configs=configs,
        completed_cadences=completed_cadences or []
    )
    
    router = CadenceRouter()
    result = router.route(request)
    
    return result.to_dict()
