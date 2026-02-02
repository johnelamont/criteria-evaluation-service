"""
Data models for cadence routing application.

Maps Zoho custom module fields to Python objects.
"""
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
import json


@dataclass
class CadenceConfig:
    """
    Represents a cadence routing configuration from Zoho custom module.
    
    Maps to fields in "Rule_Based_Configurations" custom module.
    """
    # Core identification
    configuration_name: str
    application_type: str
    result_value: str  # Cadence ID or other result
    
    # Criteria and logic
    eligibility_criteria_json: Dict[str, Any]
    version: int = 1
    priority: int = 999
    
    # Status and behavior
    status: str = "Active"
    is_repeatable: bool = False
    
    # Context and metadata
    application_context: Optional[str] = None
    result_metadata_json: Optional[Dict[str, Any]] = None
    description: Optional[str] = None
    notes: Optional[str] = None
    
    # Testing fields
    connected_record: Optional[str] = None
    last_test_result: Optional[str] = None
    last_test_date: Optional[str] = None
    
    def __post_init__(self):
        """Parse JSON strings if needed."""
        # Parse eligibility_criteria_json if it's a string
        if isinstance(self.eligibility_criteria_json, str):
            try:
                self.eligibility_criteria_json = json.loads(self.eligibility_criteria_json)
            except json.JSONDecodeError:
                raise ValueError(f"Invalid JSON in eligibility_criteria_json: {self.eligibility_criteria_json}")
        
        # Parse result_metadata_json if it's a string
        if isinstance(self.result_metadata_json, str):
            try:
                self.result_metadata_json = json.loads(self.result_metadata_json)
            except json.JSONDecodeError:
                self.result_metadata_json = {}
    
    @classmethod
    def from_zoho_record(cls, record: Dict[str, Any]) -> 'CadenceConfig':
        """
        Create CadenceConfig from Zoho API record.
        
        Args:
            record: Raw record from Zoho API
        
        Returns:
            CadenceConfig instance
        """
        return cls(
            configuration_name=record.get('Configuration_Name', ''),
            application_type=record.get('Application_Type', ''),
            application_context=record.get('Application_Context'),
            version=int(record.get('Version', 1)),
            priority=int(record.get('Priority', 999)),
            status=record.get('Status', 'Active'),
            is_repeatable=bool(record.get('Is_Repeatable', False)),
            eligibility_criteria_json=record.get('Eligibility_Criteria_JSON', {}),
            result_value=record.get('Result_Value', ''),
            result_metadata_json=record.get('Result_Metadata_JSON'),
            description=record.get('Description'),
            notes=record.get('Notes'),
            connected_record=record.get('Connected_Record'),
            last_test_result=record.get('Last_Test_Result'),
            last_test_date=record.get('Last_Test_Date')
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'configuration_name': self.configuration_name,
            'application_type': self.application_type,
            'application_context': self.application_context,
            'version': self.version,
            'priority': self.priority,
            'status': self.status,
            'is_repeatable': self.is_repeatable,
            'eligibility_criteria': self.eligibility_criteria_json,
            'result_value': self.result_value,
            'result_metadata': self.result_metadata_json,
            'description': self.description
        }


@dataclass
class RoutingRequest:
    """Request payload for cadence routing."""
    lead_data: Dict[str, Any]
    configs: List[Dict[str, Any]]
    completed_cadences: List[str] = field(default_factory=list)
    application_type: str = "Cadence Routing"
    
    def get_parsed_configs(self) -> List[CadenceConfig]:
        """Parse configs into CadenceConfig objects."""
        parsed = []
        for config_dict in self.configs:
            try:
                config = CadenceConfig.from_zoho_record(config_dict)
                parsed.append(config)
            except Exception as e:
                # Log error but continue with other configs
                print(f"Warning: Failed to parse config: {e}")
                continue
        return parsed
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RoutingRequest':
        """Create from request JSON."""
        return cls(
            lead_data=data.get('lead_data', {}),
            configs=data.get('configs', []),
            completed_cadences=data.get('completed_cadences', []),
            application_type=data.get('application_type', 'Cadence Routing')
        )


@dataclass
class RoutingResult:
    """Result of cadence routing evaluation."""
    success: bool
    cadence_name: Optional[str] = None
    cadence_id: Optional[str] = None
    routing_profile: Optional[str] = None
    version: Optional[int] = None
    priority: Optional[int] = None
    matched_criteria: Optional[Dict[str, Any]] = None
    reason: Optional[str] = None
    evaluated_count: int = 0
    execution_time_ms: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON response."""
        result = {
            'success': self.success,
            'evaluated_count': self.evaluated_count
        }
        
        if self.success:
            result.update({
                'cadence_name': self.cadence_name,
                'cadence_id': self.cadence_id,
                'routing_profile': self.routing_profile,
                'version': self.version,
                'priority': self.priority,
                'matched_criteria': self.matched_criteria
            })
        else:
            result['reason'] = self.reason
        
        if self.execution_time_ms is not None:
            result['execution_time_ms'] = round(self.execution_time_ms, 2)
        
        return result
    
    @classmethod
    def success_result(
        cls, 
        config: CadenceConfig,
        matched_criteria: Dict[str, Any],
        evaluated_count: int = 0,
        execution_time_ms: Optional[float] = None
    ) -> 'RoutingResult':
        """Create a successful routing result."""
        metadata = config.result_metadata_json or {}
        
        return cls(
            success=True,
            cadence_name=config.configuration_name,
            cadence_id=config.result_value,
            routing_profile=metadata.get('routing_profile', config.application_context),
            version=config.version,
            priority=config.priority,
            matched_criteria=matched_criteria,
            evaluated_count=evaluated_count,
            execution_time_ms=execution_time_ms
        )
    
    @classmethod
    def failure_result(
        cls, 
        reason: str,
        evaluated_count: int = 0,
        execution_time_ms: Optional[float] = None
    ) -> 'RoutingResult':
        """Create a failure routing result."""
        return cls(
            success=False,
            reason=reason,
            evaluated_count=evaluated_count,
            execution_time_ms=execution_time_ms
        )


@dataclass
class ValidationRequest:
    """Request payload for criteria validation."""
    data: Dict[str, Any]
    criteria: Dict[str, Any]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ValidationRequest':
        """Create from request JSON."""
        return cls(
            data=data.get('data', {}),
            criteria=data.get('criteria', {})
        )


@dataclass
class ValidationResult:
    """Result of criteria validation."""
    matched: bool
    evaluation_details: Dict[str, Any]
    errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON response."""
        return {
            'matched': self.matched,
            'evaluation_details': self.evaluation_details,
            'errors': self.errors
        }
