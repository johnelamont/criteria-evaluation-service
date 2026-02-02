"""
Cadence Routing Application

Uses the generic criteria evaluation engine to route leads to appropriate cadences.

Example usage:
    from applications.cadence_routing import CadenceRouter, RoutingRequest
    
    router = CadenceRouter()
    
    request = RoutingRequest(
        lead_data={
            "lead_status": "New",
            "email": "",
            "phone": "(555) 123-4567",
            "email_opt_out": False
        },
        configs=[
            {
                "Configuration_Name": "Call Cadence V2",
                "Application_Type": "Cadence Routing",
                "Version": 2,
                "Priority": 2,
                "Is_Repeatable": False,
                "Eligibility_Criteria_JSON": {...},
                "Result_Value": "23456789012345678"
            }
        ],
        completed_cadences=["Call Cadence"]
    )
    
    result = router.route(request)
    
    if result.success:
        print(f"Selected: {result.cadence_name}")
    else:
        print(f"Failed: {result.reason}")
"""

from .router import CadenceRouter, route_cadence
from .models import (
    CadenceConfig,
    RoutingRequest,
    RoutingResult,
    ValidationRequest,
    ValidationResult
)
from .validators import (
    validate_routing_request,
    validate_validation_request,
    validate_config,
    sanitize_lead_data
)

__all__ = [
    # Main router
    'CadenceRouter',
    'route_cadence',
    
    # Models
    'CadenceConfig',
    'RoutingRequest',
    'RoutingResult',
    'ValidationRequest',
    'ValidationResult',
    
    # Validators
    'validate_routing_request',
    'validate_validation_request',
    'validate_config',
    'sanitize_lead_data',
]
