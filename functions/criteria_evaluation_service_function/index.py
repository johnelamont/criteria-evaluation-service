"""
Criteria Evaluation Service - Flask API

Advanced I/O Catalyst function with multiple endpoints:
- POST /api/route-cadence - Route leads to cadences
- POST /api/evaluate - Generic criteria evaluation
- POST /api/validate-criteria - Test criteria against data
- GET /health - Health check
"""
import logging
from flask import Request, jsonify
from datetime import datetime
import traceback

# Import our modules
from criteria_engine import CriteriaEvaluator, get_supported_operators
from applications.cadence_routing import (
    CadenceRouter,
    RoutingRequest,
    ValidationRequest,
    validate_routing_request,
    validate_validation_request
)
from utils import (
    success_response,
    error_response,
    validation_error_response,
    server_error_response
)

# Initialize logger
logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(request: Request):
    """
    Main request handler for Advanced I/O function.
    Routes requests to appropriate endpoint handlers.
    """
    # Log request
    logger.info(f"Request: {request.method} {request.path}")
    
    try:
        # Route to appropriate handler
        if request.path == "/health" and request.method == "GET":
            return handle_health(request)
        
        elif request.path == "/api/route-cadence" and request.method == "POST":
            return handle_route_cadence(request)
        
        elif request.path == "/api/evaluate" and request.method == "POST":
            return handle_evaluate(request)
        
        elif request.path == "/api/validate-criteria" and request.method == "POST":
            return handle_validate_criteria(request)
        
        # ✨ NEW - Added this section
        elif request.path == "/api/parse-workflow-conditions" and request.method == "POST":
            return handle_parse_workflow_conditions(request)
        # ✨ END NEW
        
        elif request.path == "/" and request.method == "GET":
            return handle_root(request)
        
        else:
            return error_response(
                error="Not Found",
                details=f"Endpoint not found: {request.method} {request.path}",
                status_code=404
            )
    
    except Exception as e:
        logger.error(f"Unhandled error: {str(e)}")
        logger.error(traceback.format_exc())
        return server_error_response(f"Unexpected error: {str(e)}")


def handle_root(request: Request):
    """Handle root endpoint - API information."""
    return success_response({
        'service': 'Criteria Evaluation Service',
        'version': '1.0.0',
        'status': 'active',
        'endpoints': {
            'health': 'GET /health',
            'route_cadence': 'POST /api/route-cadence',
            'evaluate': 'POST /api/evaluate',
            'validate_criteria': 'POST /api/validate-criteria',
            'parse_workflow_conditions': 'POST /api/parse-workflow-conditions'  # ✨ NEW
        },
        'documentation': 'See project README for detailed API documentation'
    })


def handle_health(request: Request):
    """
    Health check endpoint.
    
    GET /health
    
    Returns:
        200: Service is healthy
    """
    return success_response({
        'status': 'healthy',
        'service': 'criteria-evaluation-service',
        'version': '1.0.0',
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'components': {
            'criteria_engine': 'operational',
            'cadence_routing': 'operational'
        }
    })


def handle_route_cadence(request: Request):
    """
    Route a lead to the next eligible cadence.
    
    POST /api/route-cadence
    
    Request Body:
        {
            "lead_data": {...},
            "configs": [...],
            "completed_cadences": [...]
        }
    
    Returns:
        200: Success or failure result with details
        400: Validation error
        500: Server error
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return validation_error_response("Request body is required")
        
        # Validate request
        is_valid, error_msg = validate_routing_request(data)
        if not is_valid:
            return validation_error_response(error_msg)
        
        # Parse request
        routing_request = RoutingRequest.from_dict(data)
        
        # Route the cadence
        router = CadenceRouter()
        result = router.route(routing_request)
        
        # Return result
        logger.info(f"Routing result: success={result.success}, "
                   f"cadence={result.cadence_name}, "
                   f"time={result.execution_time_ms}ms")
        
        return success_response(result.to_dict())
    
    except Exception as e:
        logger.error(f"Error in route_cadence: {str(e)}")
        logger.error(traceback.format_exc())
        return server_error_response(f"Routing error: {str(e)}")


def handle_evaluate(request: Request):
    """
    Generic criteria evaluation endpoint.
    
    POST /api/evaluate
    
    Request Body:
        {
            "data": {...},
            "criteria": {...}
        }
    
    Returns:
        200: Evaluation result with match status and details
        400: Validation error
        500: Server error
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return validation_error_response("Request body is required")
        
        # Validate required fields
        if 'data' not in data:
            return validation_error_response("Missing required field: 'data'")
        
        if 'criteria' not in data:
            return validation_error_response("Missing required field: 'criteria'")
        
        # Evaluate criteria
        evaluator = CriteriaEvaluator()
        result = evaluator.evaluate(data['criteria'], data['data'])
        
        logger.info(f"Evaluation result: matched={result.matched}")
        
        return success_response(result.to_dict())
    
    except Exception as e:
        logger.error(f"Error in evaluate: {str(e)}")
        logger.error(traceback.format_exc())
        return server_error_response(f"Evaluation error: {str(e)}")


def handle_validate_criteria(request: Request):
    """
    Validate criteria against test data (for testing configurations).
    
    POST /api/validate-criteria
    
    Request Body:
        {
            "data": {...},
            "criteria": {...}
        }
    
    Returns:
        200: Validation result with detailed evaluation
        400: Validation error
        500: Server error
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return validation_error_response("Request body is required")
        
        # Validate request
        is_valid, error_msg = validate_validation_request(data)
        if not is_valid:
            return validation_error_response(error_msg)
        
        # Parse request
        validation_request = ValidationRequest.from_dict(data)
        
        # Use cadence router's validate_criteria method
        router = CadenceRouter()
        result = router.validate_criteria(
            validation_request.criteria,
            validation_request.data
        )
        
        logger.info(f"Validation result: matched={result['matched']}")
        
        return success_response(result)
    
    except Exception as e:
        logger.error(f"Error in validate_criteria: {str(e)}")
        logger.error(traceback.format_exc())
        return server_error_response(f"Validation error: {str(e)}")

def handle_parse_workflow_conditions(request: Request):
    """
    Parse Zoho workflow conditions into Eligibility_Criteria_JSON.
    
    POST /api/parse-workflow-conditions
    
    Request Body (Option 1 - Raw Text):
        {
            "workflow_text": "1\\tLead Status ISN'T Inbound Request\\n2\\tEmail IS EMPTY\\nCriteria Pattern\\t( 1 and 2 )",
            "field_metadata": {
                "Lead Status": "Lead_Status",
                "Email": "Email"
            }
        }
    
    Request Body (Option 2 - Pre-parsed):
        {
            "conditions": {
                1: "Lead Status ISN'T Inbound Request",
                2: "Email IS EMPTY"
            },
            "pattern": "( 1 and 2 )",
            "field_metadata": {
                "Lead Status": "Lead_Status",
                "Email": "Email"
            }
        }
    
    Returns:
        200: Parsed criteria JSON with validation
        400: Validation error
        500: Server error
    """
    try:
        # Import parser from parsers package
        from parsers import EnhancedZohoConditionParser, parse_workflow_text
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return validation_error_response("Request body is required")
        
        # Validate field_metadata is present
        if 'field_metadata' not in data:
            return validation_error_response("Missing required field: 'field_metadata'")
        
        # Check which format was provided
        if 'workflow_text' in data:
            # Raw text format - parse it
            try:
                conditions, pattern = parse_workflow_text(data['workflow_text'])
                logger.info(f"Parsed workflow_text into {len(conditions)} conditions")
            except ValueError as e:
                return validation_error_response(f"Invalid workflow_text format: {str(e)}")
        
        elif 'conditions' in data and 'pattern' in data:
            # Pre-parsed format
            conditions = data['conditions']
            pattern = data['pattern']
        
        else:
            return validation_error_response(
                "Request must include either 'workflow_text' OR both 'conditions' and 'pattern'"
            )
        
        # Parse conditions
        parser = EnhancedZohoConditionParser(field_metadata=data['field_metadata'])
        
        # Parse and optimize
        result = parser.parse_and_optimize(
            conditions, 
            pattern,
            data['field_metadata']
        )
        
        # Validate - check for unknown fields
        unknown_fields = parser.validate_field_names(result)
        
        if unknown_fields:
            logger.warning(f"Unknown fields in parse: {unknown_fields}")
            return validation_error_response(
                f"Could not map the following field labels to API names: {', '.join(unknown_fields)}. " +
                "Check that field_metadata contains all fields used in conditions."
            )
        
        logger.info(f"Successfully parsed {len(conditions)} conditions")
        
        return success_response({
            'success': True,
            'eligibility_criteria': result,
            'conditions_count': len(conditions),
            'fields_mapped': len(data['field_metadata']),
            'unknown_fields': unknown_fields
        })
    
    except Exception as e:
        logger.error(f"Error in parse_workflow_conditions: {str(e)}")
        logger.error(traceback.format_exc())
        return server_error_response(f"Parse error: {str(e)}")
    
# Helper endpoint for debugging - list supported operators
def handle_operators(request: Request):
    """
    Get list of supported operators.
    
    GET /api/operators
    
    Returns:
        200: List of supported operators
    """
    operators = get_supported_operators()
    
    return success_response({
        'operators': operators,
        'count': len(operators),
        'documentation': {
            'comparison': ['equals', 'not_equals', 'in', 'not_in', 'greater_than', 'less_than', 
                          'greater_than_or_equal', 'less_than_or_equal'],
            'string': ['contains', 'not_contains', 'starts_with', 'ends_with'],
            'existence': ['is_empty', 'is_not_empty']
        }
    })


# Add operators endpoint to routing
original_handler = handler

def handler(request: Request):
    """Extended handler with operators endpoint."""
    if request.path == "/api/operators" and request.method == "GET":
        return handle_operators(request)
    return original_handler(request)
