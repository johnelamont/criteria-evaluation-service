"""
Quick test to verify the criteria engine works.
Run this to test the evaluation engine before integrating with Flask.
"""
import sys
import os

# Add parent directory to path so we can import criteria_engine
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from criteria_engine import CriteriaEvaluator


def test_simple_criteria():
    """Test simple field conditions."""
    print("\n=== Test 1: Simple Criteria ===")
    
    evaluator = CriteriaEvaluator()
    
    criteria = {
        "lead_status": {"not_in": ["Inbound Request", "Auto Prospecting Queue"]},
        "phone": {"is_not_empty": True}
    }
    
    lead_data = {
        "lead_status": "New",
        "phone": "(555) 123-4567"
    }
    
    result = evaluator.evaluate(criteria, lead_data)
    
    print(f"Matched: {result.matched}")
    print(f"Details: {result.evaluation_details}")
    print(f"Errors: {result.errors}")
    
    assert result.matched == True, "Expected match"
    print("✓ Test passed!")


def test_or_logic():
    """Test OR logic."""
    print("\n=== Test 2: OR Logic ===")
    
    evaluator = CriteriaEvaluator()
    
    criteria = {
        "or": [
            {"email": {"is_empty": True}},
            {"email_opt_out": True}
        ]
    }
    
    # Test case 1: Empty email
    lead_data_1 = {
        "email": "",
        "email_opt_out": False
    }
    
    result_1 = evaluator.evaluate(criteria, lead_data_1)
    print(f"Test 1 - Matched: {result_1.matched}")
    assert result_1.matched == True, "Expected match (empty email)"
    
    # Test case 2: Opted out
    lead_data_2 = {
        "email": "test@example.com",
        "email_opt_out": True
    }
    
    result_2 = evaluator.evaluate(criteria, lead_data_2)
    print(f"Test 2 - Matched: {result_2.matched}")
    assert result_2.matched == True, "Expected match (opted out)"
    
    # Test case 3: Neither condition met
    lead_data_3 = {
        "email": "test@example.com",
        "email_opt_out": False
    }
    
    result_3 = evaluator.evaluate(criteria, lead_data_3)
    print(f"Test 3 - Matched: {result_3.matched}")
    assert result_3.matched == False, "Expected no match"
    
    print("✓ All OR tests passed!")


def test_complex_nested():
    """Test complex nested criteria (replicating CONDITION 1)."""
    print("\n=== Test 3: Complex Nested (CONDITION 1) ===")
    
    evaluator = CriteriaEvaluator()
    
    # CONDITION 1: Call Cadence
    criteria = {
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
    }
    
    # Should match: no email, has phone
    lead_data = {
        "lead_status": "New",
        "email": "",
        "hunter_io_email_status": None,
        "phone": "(555) 123-4567",
        "email_opt_out": False
    }
    
    result = evaluator.evaluate(criteria, lead_data)
    
    print(f"Matched: {result.matched}")
    print(f"Evaluation details: {result.evaluation_details}")
    
    assert result.matched == True, "Expected match"
    print("✓ Complex nested test passed!")


def test_all_operators():
    """Test various operators."""
    print("\n=== Test 4: Various Operators ===")
    
    evaluator = CriteriaEvaluator()
    
    # Test greater_than
    criteria1 = {"company_size": {"greater_than": 500}}
    data1 = {"company_size": 1000}
    result1 = evaluator.evaluate(criteria1, data1)
    print(f"Greater than: {result1.matched}")
    assert result1.matched == True
    
    # Test contains
    criteria2 = {"description": {"contains": "software"}}
    data2 = {"description": "We are a software company"}
    result2 = evaluator.evaluate(criteria2, data2)
    print(f"Contains: {result2.matched}")
    assert result2.matched == True
    
    # Test starts_with
    criteria3 = {"email": {"starts_with": "admin"}}
    data3 = {"email": "admin@example.com"}
    result3 = evaluator.evaluate(criteria3, data3)
    print(f"Starts with: {result3.matched}")
    assert result3.matched == True
    
    print("✓ All operator tests passed!")


if __name__ == "__main__":
    print("Testing Criteria Evaluation Engine...")
    
    try:
        test_simple_criteria()
        test_or_logic()
        test_complex_nested()
        test_all_operators()
        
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
