"""
Test the cadence routing application.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from applications.cadence_routing import CadenceRouter, RoutingRequest


def test_basic_routing():
    """Test basic cadence routing."""
    print("\n=== Test 1: Basic Routing ===")
    
    router = CadenceRouter()
    
    # Sample configs
    configs = [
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
            "Result_Value": "12345678901234567",
            "Result_Metadata_JSON": {
                "routing_profile": "Outbound-CallOnly"
            }
        }
    ]
    
    # Lead data that matches
    lead_data = {
        "lead_status": "New",
        "phone": "(555) 123-4567",
        "email": ""
    }
    
    request = RoutingRequest(
        lead_data=lead_data,
        configs=configs,
        completed_cadences=[]
    )
    
    result = router.route(request)
    
    print(f"Success: {result.success}")
    print(f"Cadence: {result.cadence_name}")
    print(f"Execution time: {result.execution_time_ms}ms")
    
    assert result.success == True, "Expected successful routing"
    assert result.cadence_name == "Call Cadence", "Expected Call Cadence"
    
    print("✓ Test passed!")


def test_skip_completed():
    """Test that completed cadences are skipped."""
    print("\n=== Test 2: Skip Completed Cadences ===")
    
    router = CadenceRouter()
    
    # Two versions of same cadence
    configs = [
        {
            "Configuration_Name": "Call Cadence",
            "Application_Type": "Cadence Routing",
            "Version": 1,
            "Priority": 1,
            "Is_Repeatable": False,
            "Eligibility_Criteria_JSON": {
                "phone": {"is_not_empty": True}
            },
            "Result_Value": "12345678901234567"
        },
        {
            "Configuration_Name": "Call Cadence V2",
            "Application_Type": "Cadence Routing",
            "Version": 2,
            "Priority": 2,
            "Is_Repeatable": False,
            "Eligibility_Criteria_JSON": {
                "phone": {"is_not_empty": True}
            },
            "Result_Value": "23456789012345678"
        }
    ]
    
    lead_data = {"phone": "(555) 123-4567"}
    
    # Lead has completed V1
    request = RoutingRequest(
        lead_data=lead_data,
        configs=configs,
        completed_cadences=["Call Cadence"]
    )
    
    result = router.route(request)
    
    print(f"Success: {result.success}")
    print(f"Selected: {result.cadence_name}")
    print(f"Version: {result.version}")
    
    assert result.success == True, "Expected successful routing"
    assert result.cadence_name == "Call Cadence V2", "Expected V2"
    assert result.version == 2, "Expected version 2"
    
    print("✓ Test passed!")


def test_no_match():
    """Test when no cadences match."""
    print("\n=== Test 3: No Matching Cadences ===")
    
    router = CadenceRouter()
    
    configs = [
        {
            "Configuration_Name": "Call Cadence",
            "Application_Type": "Cadence Routing",
            "Version": 1,
            "Priority": 1,
            "Is_Repeatable": False,
            "Eligibility_Criteria_JSON": {
                "phone": {"is_not_empty": True},
                "email": {"is_not_empty": True}  # Requires both phone AND email
            },
            "Result_Value": "12345678901234567"
        }
    ]
    
    # Lead has phone but no email - won't match
    lead_data = {
        "phone": "(555) 123-4567",
        "email": ""
    }
    
    request = RoutingRequest(
        lead_data=lead_data,
        configs=configs,
        completed_cadences=[]
    )
    
    result = router.route(request)
    
    print(f"Success: {result.success}")
    print(f"Reason: {result.reason}")
    print(f"Evaluated: {result.evaluated_count} configs")
    
    assert result.success == False, "Expected failure"
    assert "No eligible cadences found" in result.reason, "Expected no match reason"
    assert result.evaluated_count == 1, "Expected 1 config evaluated"
    
    print("✓ Test passed!")


def test_all_exhausted():
    """Test when all cadences are exhausted."""
    print("\n=== Test 4: All Cadences Exhausted ===")
    
    router = CadenceRouter()
    
    configs = [
        {
            "Configuration_Name": "Call Cadence",
            "Version": 1,
            "Priority": 1,
            "Is_Repeatable": False,
            "Eligibility_Criteria_JSON": {"phone": {"is_not_empty": True}},
            "Result_Value": "111",
            "Application_Type": "Cadence Routing"
        },
        {
            "Configuration_Name": "Call Cadence V2",
            "Version": 2,
            "Priority": 2,
            "Is_Repeatable": False,
            "Eligibility_Criteria_JSON": {"phone": {"is_not_empty": True}},
            "Result_Value": "222",
            "Application_Type": "Cadence Routing"
        }
    ]
    
    lead_data = {"phone": "(555) 123-4567"}
    
    # Lead has completed both
    request = RoutingRequest(
        lead_data=lead_data,
        configs=configs,
        completed_cadences=["Call Cadence", "Call Cadence V2"]
    )
    
    result = router.route(request)
    
    print(f"Success: {result.success}")
    print(f"Reason: {result.reason}")
    
    assert result.success == False, "Expected failure"
    assert "exhausted" in result.reason.lower(), "Expected exhausted message"
    
    print("✓ Test passed!")


def test_priority_ordering():
    """Test that priority ordering works."""
    print("\n=== Test 5: Priority Ordering ===")
    
    router = CadenceRouter()
    
    # Two configs that both match, different priorities
    configs = [
        {
            "Configuration_Name": "Low Priority Cadence",
            "Version": 1,
            "Priority": 999,  # Lower priority
            "Is_Repeatable": False,
            "Eligibility_Criteria_JSON": {"phone": {"is_not_empty": True}},
            "Result_Value": "999",
            "Application_Type": "Cadence Routing"
        },
        {
            "Configuration_Name": "High Priority Cadence",
            "Version": 1,
            "Priority": 1,  # Higher priority
            "Is_Repeatable": False,
            "Eligibility_Criteria_JSON": {"phone": {"is_not_empty": True}},
            "Result_Value": "111",
            "Application_Type": "Cadence Routing"
        }
    ]
    
    lead_data = {"phone": "(555) 123-4567"}
    
    request = RoutingRequest(
        lead_data=lead_data,
        configs=configs,
        completed_cadences=[]
    )
    
    result = router.route(request)
    
    print(f"Selected: {result.cadence_name}")
    print(f"Priority: {result.priority}")
    
    assert result.cadence_name == "High Priority Cadence", "Expected high priority selected"
    assert result.priority == 1, "Expected priority 1"
    
    print("✓ Test passed!")


def test_complex_criteria():
    """Test with complex nested criteria (CONDITION 1)."""
    print("\n=== Test 6: Complex Nested Criteria ===")
    
    router = CadenceRouter()
    
    # CONDITION 1: Call Cadence
    configs = [
        {
            "Configuration_Name": "Call Cadence",
            "Application_Type": "Cadence Routing",
            "Application_Context": "Outbound-CallOnly",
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
    ]
    
    # Should match: no email, has phone, not in excluded statuses
    lead_data = {
        "lead_status": "New",
        "email": "",
        "hunter_io_email_status": None,
        "phone": "(555) 123-4567",
        "email_opt_out": False
    }
    
    request = RoutingRequest(
        lead_data=lead_data,
        configs=configs,
        completed_cadences=[]
    )
    
    result = router.route(request)
    
    print(f"Success: {result.success}")
    print(f"Cadence: {result.cadence_name}")
    print(f"Profile: {result.routing_profile}")
    
    assert result.success == True, "Expected successful routing"
    assert result.cadence_name == "Call Cadence", "Expected Call Cadence"
    assert result.routing_profile == "Outbound-CallOnly", "Expected Outbound-CallOnly profile"
    
    print("✓ Test passed!")


if __name__ == "__main__":
    print("Testing Cadence Router...")
    
    try:
        test_basic_routing()
        test_skip_completed()
        test_no_match()
        test_all_exhausted()
        test_priority_ordering()
        test_complex_criteria()
        
        print("\n" + "="*50)
        print("✓ ALL TESTS PASSED!")
        print("="*50)
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
