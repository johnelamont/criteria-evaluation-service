# Criteria Evaluation Service

A generic, configuration-driven criteria evaluation engine for Zoho CRM with a cadence routing application.

## Overview

This service solves the cadence routing problem by replacing hardcoded workflow logic with configurable rules stored in a Zoho custom module. When a Lead is recycled from a Contact, the system automatically selects the next appropriate cadence without code changes.

**Core Benefit**: Add new cadences and modify routing logic in minutes, not weeks.

## Architecture

```
criteria-evaluation-service/
├── criteria_engine/           # Generic evaluation engine (reusable)
│   ├── evaluator.py          # Core recursive evaluator
│   ├── operators.py          # 14 supported operators
│   ├── models.py             # Data models
│   └── exceptions.py         # Custom exceptions
│
├── applications/             # Domain-specific applications
│   └── cadence_routing/      # Cadence routing logic
│       ├── router.py         # CadenceRouter class
│       ├── models.py         # Cadence data models
│       └── validators.py     # Input validation
│
├── utils/                    # Utilities
│   └── response.py          # API response helpers
│
├── index.py                 # Flask API (main entry point)
├── requirements.txt         # Python dependencies
│
├── test_engine.py          # Test generic engine
├── test_router.py          # Test cadence router
└── test_api.py             # API examples
```

## Features

### Generic Criteria Engine

✅ **Reusable** - Works with any data and criteria  
✅ **Recursive** - Supports nested and/or/not logic  
✅ **Fast** - 30-50ms to evaluate 20 configs  
✅ **14 Operators** - Comparison, string, existence  
✅ **Detailed Results** - Field-by-field evaluation breakdown  

### Cadence Routing Application

✅ **Never re-enrolls** in completed non-repeatable cadences  
✅ **Priority-based** selection (lower number = higher priority)  
✅ **Version support** - V1, V2, V3 for same cadence type  
✅ **Clear failures** - Explicit reasons when no cadence available  
✅ **Execution tracking** - Performance metrics for each request  

## API Endpoints

- **GET** `/health` - Health check
- **POST** `/api/route-cadence` - Main routing endpoint
- **POST** `/api/evaluate` - Generic criteria evaluation
- **POST** `/api/validate-criteria` - Test criteria
- **GET** `/api/operators` - List supported operators

See `API_DOCUMENTATION.md` for complete API reference.

## Quick Start

### 1. Test Locally

```bash
cd functions/criteria_evaluation_service_function

# Test generic engine
python test_engine.py

# Test cadence router
python test_router.py

# View API examples
python test_api.py
```

### 2. Deploy to Catalyst

```bash
# From project root
catalyst deploy

# View logs
catalyst logs --function criteria_evaluation_service_function
```

### 3. Test API

```bash
# Health check
curl https://your-catalyst-url.com/health

# Route cadence
curl -X POST https://your-catalyst-url.com/api/route-cadence \
  -H "Content-Type: application/json" \
  -d '{
    "lead_data": {...},
    "configs": [...],
    "completed_cadences": [...]
  }'
```

## Supported Operators

### Comparison
- `equals`, `not_equals`, `in`, `not_in`
- `greater_than`, `less_than`, `>=`, `<=`

### String
- `contains`, `not_contains`
- `starts_with`, `ends_with`

### Existence
- `is_empty`, `is_not_empty`

### Logical
- `and`, `or`, `not` (nested support)

## Example Usage

### Python (Local Testing)

```python
from criteria_engine import CriteriaEvaluator

evaluator = CriteriaEvaluator()

criteria = {
    "lead_status": {"not_in": ["Disqualified"]},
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
# result.matched = True
```

### Zoho Deluge (Production)

```deluge
// Fetch configs from custom module
configs = zoho.crm.searchRecords("Rule_Based_Configurations",
    "(Application_Type:equals:Cadence Routing) AND (Status:equals:Active)"
);

// Get lead data
leadRecord = zoho.crm.getRecordById("Leads", leadId);

// Get completed cadences
cadenceHistory = zoho.crm.getRelatedRecords("Cadence_History", "Leads", leadId);
completedCadences = [];
for each record in cadenceHistory {
    completedCadences.add(record.get("Cadence_Name"));
}

// Call API
response = invokeurl [
    url: "https://your-api.com/api/route-cadence"
    type: POST
    parameters: {
        "lead_data": leadRecord,
        "configs": configs,
        "completed_cadences": completedCadences
    }.toString()
    headers: {"Content-Type": "application/json"}
];

// Handle result
if (response.get("success")) {
    zoho.crm.updateRecord("Leads", leadId, {
        "Cadence_To_Enable": response.get("cadence_name")
    });
}
```

## Performance

- **Evaluation**: 30-50ms per 20 configs
- **Total request**: 40-100ms (typical)
- **Cold start**: 500-1000ms (first request)
- **Timeout limit**: 30 seconds (Catalyst)

## Testing

### Unit Tests

```bash
# Test criteria engine
python test_engine.py
# Tests: simple criteria, OR logic, nested AND/OR, all operators

# Test cadence router
python test_router.py
# Tests: basic routing, skip completed, no match, exhausted, priority
```

### Integration Testing

Use `test_api.py` to generate example requests for testing the deployed API.

## Configuration

### Zoho Custom Module: "Rule_Based_Configurations"

Store routing rules in Zoho:

| Field | Type | Purpose |
|-------|------|---------|
| Configuration_Name | Text | "Call Cadence V2" |
| Application_Type | Picklist | "Cadence Routing" |
| Application_Context | Text | "Outbound-CallOnly" |
| Version | Number | 2 |
| Priority | Number | 2 |
| Eligibility_Criteria_JSON | Long Text | `{...criteria...}` |
| Result_Value | Text | Cadence ID |
| Is_Repeatable | Checkbox | false |
| Status | Picklist | Active |

See `Summary.md` for complete module structure.

## Troubleshooting

### API returns 404
- Check endpoint path is correct
- Verify function deployed successfully: `catalyst logs`

### Routing returns "No eligible cadences"
- Verify configs have `Status = "Active"`
- Test criteria using `/api/validate-criteria` endpoint
- Check lead data matches criteria requirements

### Performance issues
- Check execution_time_ms in response
- Review number of configs being evaluated
- Consider caching configs in Zoho if >50 configs

### Validation errors
- Ensure all required fields present in request
- Verify JSON format is valid
- Check field names match Zoho API names

## Documentation

- `API_DOCUMENTATION.md` - Complete API reference
- `Summary.md` - Executive summary for client
- Project design docs - See root directory

## Support

For questions or issues:
1. Check API documentation
2. Review test files for examples
3. Check Catalyst logs: `catalyst logs`

## License

Internal project for BLADES client.
