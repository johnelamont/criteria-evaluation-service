"""
Test the API endpoints (for local testing with Flask development server).

Note: This requires running a local Flask server. In production, the API runs on Catalyst.
"""
import json


def print_example_requests():
    """Print example API requests for testing."""
    
    print("=" * 70)
    print("API ENDPOINT EXAMPLES")
    print("=" * 70)
    
    # Example 1: Route Cadence
    print("\n1. POST /api/route-cadence")
    print("-" * 70)
    route_request = {
        "lead_data": {
            "lead_status": "New",
            "email": "",
            "phone": "(555) 123-4567",
            "email_opt_out": False,
            "hunter_io_email_status": None,
            "date_put_into_prospecting": None
        },
        "configs": [
            {
                "Configuration_Name": "Call Cadence",
                "Application_Type": "Cadence Routing",
                "Application_Context": "Outbound-CallOnly",
                "Version": 1,
                "Priority": 1,
                "Status": "Active",
                "Is_Repeatable": False,
                "Eligibility_Criteria_JSON": {
                    "lead_status": {"not_in": ["Inbound Request"]},
                    "phone": {"is_not_empty": True},
                    "email": {"is_empty": True}
                },
                "Result_Value": "12345678901234567"
            }
        ],
        "completed_cadences": []
    }
    print(json.dumps(route_request, indent=2))
    
    # Example 2: Generic Evaluate
    print("\n\n2. POST /api/evaluate")
    print("-" * 70)
    evaluate_request = {
        "data": {
            "lead_status": "New",
            "company_size": 1000,
            "email": "test@example.com"
        },
        "criteria": {
            "lead_status": {"not_in": ["Disqualified"]},
            "company_size": {"greater_than": 500},
            "email": {"is_not_empty": True}
        }
    }
    print(json.dumps(evaluate_request, indent=2))
    
    # Example 3: Validate Criteria
    print("\n\n3. POST /api/validate-criteria")
    print("-" * 70)
    validate_request = {
        "data": {
            "lead_status": "New",
            "phone": "(555) 123-4567",
            "email": ""
        },
        "criteria": {
            "lead_status": {"not_in": ["Inbound Request"]},
            "phone": {"is_not_empty": True},
            "email": {"is_empty": True}
        }
    }
    print(json.dumps(validate_request, indent=2))
    
    # Example 4: Complex Nested Criteria
    print("\n\n4. POST /api/route-cadence (Complex Nested)")
    print("-" * 70)
    complex_request = {
        "lead_data": {
            "lead_status": "New",
            "email": "",
            "hunter_io_email_status": None,
            "phone": "(555) 123-4567",
            "email_opt_out": False,
            "date_put_into_prospecting": None
        },
        "configs": [
            {
                "Configuration_Name": "Call Cadence",
                "Application_Type": "Cadence Routing",
                "Version": 1,
                "Priority": 1,
                "Is_Repeatable": False,
                "Eligibility_Criteria_JSON": {
                    "lead_status": {
                        "not_in": [
                            "Inbound Request",
                            "Inbound Qualification",
                            "Auto Prospecting Queue"
                        ]
                    },
                    "or": [
                        {"email": {"is_empty": True}},
                        {
                            "and": [
                                {"email": {"is_not_empty": True}},
                                {
                                    "hunter_io_email_status": {
                                        "not_in": ["valid", "accept_all", "webmail"]
                                    }
                                }
                            ]
                        },
                        {"email_opt_out": True}
                    ],
                    "phone": {"is_not_empty": True}
                },
                "Result_Value": "12345678901234567"
            }
        ],
        "completed_cadences": []
    }
    print(json.dumps(complex_request, indent=2))
    
    print("\n\n" + "=" * 70)
    print("CURL EXAMPLES")
    print("=" * 70)
    
    print("\n# Health check")
    print("curl -X GET http://localhost:5000/health")
    
    print("\n# Route cadence")
    print('curl -X POST http://localhost:5000/api/route-cadence \\')
    print('  -H "Content-Type: application/json" \\')
    print('  -d \'<paste JSON from above>\'')
    
    print("\n# Evaluate criteria")
    print('curl -X POST http://localhost:5000/api/evaluate \\')
    print('  -H "Content-Type: application/json" \\')
    print('  -d \'<paste JSON from above>\'')
    
    print("\n# Validate criteria")
    print('curl -X POST http://localhost:5000/api/validate-criteria \\')
    print('  -H "Content-Type: application/json" \\')
    print('  -d \'<paste JSON from above>\'')
    
    print("\n# List operators")
    print("curl -X GET http://localhost:5000/api/operators")
    
    print("\n")


if __name__ == "__main__":
    print_example_requests()
