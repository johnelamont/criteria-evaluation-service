# Criteria Evaluation Service API

REST API for dynamic criteria evaluation and cadence routing.

## Endpoints

### 1. Health Check

**GET** `/health`

Check if the service is operational.

**Response**:
```json
{
  "status": "healthy",
  "service": "criteria-evaluation-service",
  "version": "1.0.0",
  "timestamp": "2026-01-29T10:30:00Z",
  "components": {
    "criteria_engine": "operational",
    "cadence_routing": "operational"
  }
}
```

---

### 2. Route Cadence

**POST** `/api/route-cadence`

Find the next eligible cadence for a lead.

**Request Body**:
```json
{
  "lead_data": {
    "lead_status": "New",
    "email": "",
    "phone": "(555) 123-4567",
    "email_opt_out": false,
    "hunter_io_email_status": null,
    "date_put_into_prospecting": null
  },
  "configs": [
    {
      "Configuration_Name": "Call Cadence V2",
      "Application_Type": "Cadence Routing",
      "Application_Context": "Outbound-CallOnly",
      "Version": 2,
      "Priority": 2,
      "Status": "Active",
      "Is_Repeatable": false,
      "Eligibility_Criteria_JSON": {
        "lead_status": {"not_in": ["Inbound Request"]},
        "phone": {"is_not_empty": true},
        "email": {"is_empty": true}
      },
      "Result_Value": "23456789012345678"
    }
  ],
  "completed_cadences": ["Call Cadence"]
}
```

**Success Response** (200):
```json
{
  "success": true,
  "cadence_name": "Call Cadence V2",
  "cadence_id": "23456789012345678",
  "routing_profile": "Outbound-CallOnly",
  "version": 2,
  "priority": 2,
  "matched_criteria": {
    "lead_status": {"not_in": ["Inbound Request"]},
    "phone": {"is_not_empty": true}
  },
  "evaluated_count": 1,
  "execution_time_ms": 45.23
}
```

**Failure Response** (200):
```json
{
  "success": false,
  "reason": "All cadences exhausted - Lead has completed all 3 available non-repeatable cadences",
  "evaluated_count": 3,
  "execution_time_ms": 38.12
}
```

**Validation Error** (400):
```json
{
  "error": "Validation Error",
  "details": "Missing required field: 'lead_data'"
}
```

---

### 3. Generic Evaluate

**POST** `/api/evaluate`

Evaluate any criteria against any data (generic endpoint).

**Request Body**:
```json
{
  "data": {
    "lead_status": "New",
    "company_size": 1000,
    "email": "test@example.com"
  },
  "criteria": {
    "lead_status": {"not_in": ["Disqualified"]},
    "company_size": {"greater_than": 500},
    "email": {"is_not_empty": true}
  }
}
```

**Response** (200):
```json
{
  "matched": true,
  "evaluation_details": {
    "lead_status.not_in": {
      "field_name": "lead_status",
      "operator": "not_in",
      "expected_value": ["Disqualified"],
      "actual_value": "New",
      "matched": true,
      "error": null
    },
    "company_size.greater_than": {
      "field_name": "company_size",
      "operator": "greater_than",
      "expected_value": 500,
      "actual_value": 1000,
      "matched": true,
      "error": null
    },
    "email.is_not_empty": {
      "field_name": "email",
      "operator": "is_not_empty",
      "expected_value": true,
      "actual_value": "test@example.com",
      "matched": true,
      "error": null
    }
  },
  "errors": []
}
```

---

### 4. Validate Criteria

**POST** `/api/validate-criteria`

Test criteria against sample data (used by "Test Against Connected Record" button in Zoho).

**Request Body**:
```json
{
  "data": {
    "lead_status": "New",
    "phone": "(555) 123-4567",
    "email": ""
  },
  "criteria": {
    "lead_status": {"not_in": ["Inbound Request"]},
    "phone": {"is_not_empty": true},
    "email": {"is_empty": true}
  }
}
```

**Response** (200):
```json
{
  "matched": true,
  "evaluation_details": {
    "lead_status.not_in": {
      "field_name": "lead_status",
      "operator": "not_in",
      "expected_value": ["Inbound Request"],
      "actual_value": "New",
      "matched": true
    },
    "phone.is_not_empty": {
      "field_name": "phone",
      "operator": "is_not_empty",
      "expected_value": true,
      "actual_value": "(555) 123-4567",
      "matched": true
    },
    "email.is_empty": {
      "field_name": "email",
      "operator": "is_empty",
      "expected_value": true,
      "actual_value": "",
      "matched": true
    }
  },
  "errors": []
}
```

---

### 5. List Operators

**GET** `/api/operators`

Get list of all supported operators (for documentation).

**Response** (200):
```json
{
  "operators": [
    "equals", "not_equals", "in", "not_in",
    "greater_than", "less_than", "greater_than_or_equal", "less_than_or_equal",
    "contains", "not_contains", "starts_with", "ends_with",
    "is_empty", "is_not_empty"
  ],
  "count": 14,
  "documentation": {
    "comparison": ["equals", "not_equals", "in", "not_in", "greater_than", "less_than", "greater_than_or_equal", "less_than_or_equal"],
    "string": ["contains", "not_contains", "starts_with", "ends_with"],
    "existence": ["is_empty", "is_not_empty"]
  }
}
```

---

## Supported Operators

### Comparison Operators

- `equals` - Exact match
- `not_equals` - Not equal
- `in` - Value is in list
- `not_in` - Value is not in list
- `greater_than` - Numeric >
- `less_than` - Numeric <
- `greater_than_or_equal` - Numeric >=
- `less_than_or_equal` - Numeric <=

### String Operators

- `contains` - String contains substring
- `not_contains` - String doesn't contain substring
- `starts_with` - String starts with prefix
- `ends_with` - String ends with suffix

### Existence Operators

- `is_empty` - Field is null or empty string
- `is_not_empty` - Field has a value

### Logical Operators

- `and` - All conditions must be true (list of conditions)
- `or` - At least one condition must be true (list of conditions)
- `not` - Negates the condition

---

## Example: Complex Nested Criteria

```json
{
  "lead_status": {
    "not_in": ["Inbound Request", "Auto Prospecting Queue"]
  },
  "or": [
    {"email": {"is_empty": true}},
    {
      "and": [
        {"email": {"is_not_empty": true}},
        {"hunter_io_email_status": {"not_in": ["valid", "accept_all", "webmail"]}}
      ]
    },
    {"email_opt_out": true}
  ],
  "phone": {"is_not_empty": true}
}
```

**Translation**: Lead must:
- NOT be in excluded statuses
- AND have at least ONE of:
  - No email
  - Email exists but not valid
  - Opted out of email
- AND have a phone number

---

## Error Responses

### 400 - Validation Error
```json
{
  "error": "Validation Error",
  "details": "Missing required field: 'lead_data'"
}
```

### 404 - Not Found
```json
{
  "error": "Not Found",
  "details": "Endpoint not found: POST /api/unknown"
}
```

### 500 - Server Error
```json
{
  "error": "Internal Server Error",
  "details": "Unexpected error: ..."
}
```

---

## Performance

- **Typical response time**: 40-100ms (cached configs)
- **Cold start**: 500-1000ms (first request after idle)
- **Evaluation**: 30-50ms per 20 configs
- **Timeout**: 30 seconds (Catalyst limit)

---

## Testing Locally

```bash
# Test criteria engine
python test_engine.py

# Test cadence router
python test_router.py
```

---

## Deployment

This function deploys to Zoho Catalyst as an Advanced I/O function.

```bash
# Deploy to Catalyst
catalyst deploy

# View logs
catalyst logs --function criteria_evaluation_service_function
```

---

## Integration with Zoho

See `Summary.md` for complete integration guide with Zoho Deluge functions.
