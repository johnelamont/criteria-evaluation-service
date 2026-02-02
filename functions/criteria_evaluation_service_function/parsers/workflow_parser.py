"""
Enhanced Zoho Workflow Condition Parser

Accepts field metadata from Zoho API to correctly map field labels to API names.

This version doesn't assume field names - it uses the actual mapping provided
by Zoho's metadata API.
"""
import re
import json
import logging
from typing import Dict, Any, List, Optional, Tuple

# Set up logger
logger = logging.getLogger(__name__)


def parse_workflow_text(workflow_text: str) -> Tuple[Dict[int, str], str]:
    """
    Parse raw workflow text into conditions map and pattern.
    
    Handles various formats from Zoho workflows:
    - Tab-separated: "1\\tCondition text"
    - With pattern: Line starting with "Criteria Pattern\\t( 1 and 2 )"
    - Single condition: Auto-generates pattern "( 1 )"
    - Multiple conditions without pattern: Auto-generates pattern "( 1 and 2 and ... )"
    
    Args:
        workflow_text: Raw text from Zoho workflow (tab-separated)
    
    Returns:
        Tuple of (conditions_map, pattern_string)
    
    Raises:
        ValueError: If text format is invalid or contains no parseable conditions
    """
    conditions = {}
    pattern = None
    
    lines = workflow_text.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        
        # Skip empty lines and separator lines
        if not line or line.startswith('---'):
            continue
        
        # Skip generic rule execution lines
        if 'rule will be executed' in line.lower():
            continue
        
        # Check for criteria pattern line
        if line.lower().startswith('criteria pattern'):
            # Extract pattern after tab
            if '\t' in line:
                pattern = line.split('\t', 1)[1].strip()
            elif ':' in line:
                pattern = line.split(':', 1)[1].strip()
            continue
        
        # Try to parse as numbered condition (tab-separated format)
        if '\t' in line:
            parts = line.split('\t', 1)
            if len(parts) == 2:
                try:
                    num = int(parts[0].strip())
                    condition_text = parts[1].strip()
                    if condition_text:
                        conditions[num] = condition_text
                except ValueError:
                    # Not a valid number, skip this line
                    continue
    
    # Validate we got something
    if not conditions:
        raise ValueError(
            "No conditions found in workflow text. "
            "Expected format: tab-separated lines like '1\\tCondition text'"
        )
    
    # Auto-generate pattern if not provided
    if not pattern:
        if len(conditions) == 1:
            # Single condition
            pattern = "( 1 )"
            logger.info("Auto-generated pattern for single condition: ( 1 )")
        else:
            # Multiple conditions - AND them together
            condition_nums = sorted(conditions.keys())
            pattern = "( " + " and ".join(str(n) for n in condition_nums) + " )"
            logger.info(f"Auto-generated pattern for {len(conditions)} conditions: {pattern}")
    
    return conditions, pattern


class EnhancedZohoConditionParser:
    """
    Parse Zoho workflow conditions with field metadata from Zoho API.
    
    This parser receives the actual label → API name mapping from Zoho,
    so it doesn't need to guess field names.
    """
    
    def __init__(self, field_metadata: Optional[Dict[str, str]] = None):
        """
        Initialize parser with field metadata.
        
        Args:
            field_metadata: Dict mapping field labels to API names
                           e.g., {"Lead Status": "Lead_Status", "Email": "Email"}
        """
        self.field_metadata = field_metadata or {}
    
    def parse(
        self, 
        conditions: Dict[int, str], 
        pattern: str,
        field_metadata: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Parse conditions and pattern into JSON criteria.
        
        Args:
            conditions: Dict mapping condition numbers to text
            pattern: Criteria pattern string
            field_metadata: Optional field label → API name mapping
                          (overrides instance metadata if provided)
        
        Returns:
            JSON criteria dictionary
        """
        # Use provided metadata or instance metadata
        if field_metadata:
            self.field_metadata = field_metadata
        
        self.conditions = conditions
        
        # Step 1: Parse each condition into JSON
        parsed_conditions = {}
        for num, condition_text in conditions.items():
            parsed_conditions[num] = self._parse_condition(condition_text)
        
        # Step 2: Parse the pattern and build nested structure
        result = self._parse_pattern(pattern, parsed_conditions)
        
        return result
    
    def _parse_condition(self, condition_text: str) -> Dict[str, Any]:
        """Parse a single condition into JSON format."""
        
        # Handle "IS EMPTY" (must check before "IS")
        if " IS EMPTY" in condition_text:
            field_label = condition_text.replace(" IS EMPTY", "").strip()
            field_name = self._get_api_field_name(field_label)
            return {field_name: {"is_empty": True}}
        
        # Handle "IS NOT EMPTY" (must check before "IS")
        elif " IS NOT EMPTY" in condition_text:
            field_label = condition_text.replace(" IS NOT EMPTY", "").strip()
            field_name = self._get_api_field_name(field_label)
            return {field_name: {"is_not_empty": True}}
        
        # Handle "IS GREATER THAN" (must check before "IS")
        elif " IS GREATER THAN " in condition_text:
            parts = condition_text.split(" IS GREATER THAN ", 1)
            field_label = parts[0].strip()
            value = parts[1].strip()
            field_name = self._get_api_field_name(field_label)
            
            # Try to convert to number
            try:
                value = float(value)
                if value.is_integer():
                    value = int(value)
            except ValueError:
                pass
            
            return {field_name: {"greater_than": value}}
        
        # Handle "IS LESS THAN" (must check before "IS")
        elif " IS LESS THAN " in condition_text:
            parts = condition_text.split(" IS LESS THAN ", 1)
            field_label = parts[0].strip()
            value = parts[1].strip()
            field_name = self._get_api_field_name(field_label)
            
            # Try to convert to number
            try:
                value = float(value)
                if value.is_integer():
                    value = int(value)
            except ValueError:
                pass
            
            return {field_name: {"less_than": value}}
        
        # Handle "IS Selected" (checkbox = true)
        elif " IS Selected" in condition_text:
            field_label = condition_text.replace(" IS Selected", "").strip()
            field_name = self._get_api_field_name(field_label)
            return {field_name: True}
        
        # Handle "IS Not Selected" (checkbox = false)
        elif " IS Not Selected" in condition_text or " IS not selected" in condition_text:
            field_label = condition_text.replace(" IS Not Selected", "").replace(" IS not selected", "").strip()
            field_name = self._get_api_field_name(field_label)
            return {field_name: False}
        
        # Handle "ISN'T" (list of values)
        elif " ISN'T " in condition_text:
            parts = condition_text.split(" ISN'T ", 1)
            field_label = parts[0].strip()
            values_str = parts[1].strip()
            values = [v.strip() for v in values_str.split(',')]
            
            field_name = self._get_api_field_name(field_label)
            return {field_name: {"not_in": values}}
        
        # Handle "IS" followed by comma-separated values (IN operator)
        elif re.search(r" IS (?!EMPTY|NOT|Selected|GREATER|LESS)", condition_text):
            parts = re.split(r" IS ", condition_text, 1)
            field_label = parts[0].strip()
            values_str = parts[1].strip()
            
            # Check if it's a list
            if ',' in values_str:
                values = [v.strip() for v in values_str.split(',')]
                field_name = self._get_api_field_name(field_label)
                return {field_name: {"in": values}}
            else:
                # Single value equals
                field_name = self._get_api_field_name(field_label)
                return {field_name: {"equals": values_str}}
        
        else:
            # Unknown format - return as comment with warning
            return {
                "_unparsed": condition_text,
                "_warning": "Could not parse this condition - manual review needed"
            }
    
    def _get_api_field_name(self, field_label: str) -> str:
        """
        Get API field name from field label using metadata.
        
        Args:
            field_label: Field label as shown in UI
        
        Returns:
            API field name
        """
        # Check if we have metadata for this field
        if field_label in self.field_metadata:
            return self.field_metadata[field_label]
        
        # If not found, return a placeholder with the original label
        # This allows manual correction later
        return f"UNKNOWN_FIELD__{field_label.replace(' ', '_')}"
    
    def _parse_pattern(
        self, 
        pattern: str, 
        parsed_conditions: Dict[int, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse the criteria pattern into nested JSON structure."""
        tokens = self._tokenize(pattern)
        result = self._build_tree(tokens, parsed_conditions)
        return result
    
    def _tokenize(self, pattern: str) -> List[str]:
        """Tokenize the pattern string."""
        pattern = pattern.replace('(', ' ( ')
        pattern = pattern.replace(')', ' ) ')
        tokens = pattern.split()
        return tokens
    
    def _build_tree(
        self, 
        tokens: List[str], 
        parsed_conditions: Dict[int, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Build a tree from tokens (recursive descent parser)."""
        self.tokens = tokens
        self.pos = 0
        self.parsed_conditions = parsed_conditions
        return self._parse_expression()
    
    def _parse_expression(self) -> Any:
        """Parse an expression (handles AND, OR, NOT)."""
        left = self._parse_term()
        
        while self.pos < len(self.tokens):
            token = self.tokens[self.pos]
            
            if token.lower() == 'and':
                self.pos += 1
                right = self._parse_term()
                
                if isinstance(left, dict) and 'and' in left:
                    left['and'].append(right)
                else:
                    left = {'and': [left, right]}
            
            elif token.lower() == 'or':
                self.pos += 1
                right = self._parse_term()
                
                if isinstance(left, dict) and 'or' in left:
                    left['or'].append(right)
                else:
                    left = {'or': [left, right]}
            
            elif token == ')':
                break
            
            else:
                break
        
        return left
    
    def _parse_term(self) -> Any:
        """Parse a term (condition number or parenthesized expression)."""
        if self.pos >= len(self.tokens):
            return {}
        
        token = self.tokens[self.pos]
        
        if token == '(':
            self.pos += 1
            result = self._parse_expression()
            
            if self.pos < len(self.tokens) and self.tokens[self.pos] == ')':
                self.pos += 1
            
            return result
        
        elif token.lower() == 'not':
            self.pos += 1
            operand = self._parse_term()
            return {'not': operand}
        
        else:
            try:
                num = int(token)
                self.pos += 1
                return self.parsed_conditions.get(num, {})
            except ValueError:
                self.pos += 1
                return {}
    
    def optimize(self, criteria: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize the criteria by combining redundant conditions."""
        if not isinstance(criteria, dict):
            return criteria
        
        # Handle AND operations
        if 'and' in criteria:
            conditions = criteria['and']
            
            # Group by field and operator
            grouped = {}
            other_conditions = []
            
            for condition in conditions:
                if isinstance(condition, dict) and len(condition) == 1:
                    field_name = list(condition.keys())[0]
                    field_criteria = condition[field_name]
                    
                    if isinstance(field_criteria, dict) and 'not_in' in field_criteria:
                        key = (field_name, 'not_in')
                        if key not in grouped:
                            grouped[key] = []
                        grouped[key].extend(field_criteria['not_in'])
                    else:
                        other_conditions.append(self.optimize(condition))
                else:
                    other_conditions.append(self.optimize(condition))
            
            # Rebuild AND with combined conditions
            new_conditions = []
            for (field_name, operator), values in grouped.items():
                new_conditions.append({field_name: {operator: values}})
            
            new_conditions.extend(other_conditions)
            
            if len(new_conditions) == 1:
                return new_conditions[0]
            else:
                return {'and': new_conditions}
        
        # Handle OR operations
        elif 'or' in criteria:
            conditions = [self.optimize(c) for c in criteria['or']]
            return {'or': conditions}
        
        # Handle NOT operations
        elif 'not' in criteria:
            return {'not': self.optimize(criteria['not'])}
        
        # Base case
        return criteria
    
    def parse_and_optimize(
        self, 
        conditions: Dict[int, str], 
        pattern: str,
        field_metadata: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Parse conditions and pattern, then optimize."""
        result = self.parse(conditions, pattern, field_metadata)
        return self.optimize(result)
    
    def validate_field_names(self, criteria: Dict[str, Any]) -> List[str]:
        """
        Check for unknown field names in parsed criteria.
        
        Returns:
            List of field names that couldn't be mapped
        """
        unknown_fields = []
        
        def check_dict(obj):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    if key.startswith('UNKNOWN_FIELD__'):
                        unknown_fields.append(key.replace('UNKNOWN_FIELD__', ''))
                    if isinstance(value, (dict, list)):
                        check_dict(value)
            elif isinstance(obj, list):
                for item in obj:
                    check_dict(item)
        
        check_dict(criteria)
        return unknown_fields


def parse_with_metadata(
    conditions: Dict[int, str],
    pattern: str,
    field_metadata: Dict[str, str]
) -> Dict[str, Any]:
    """
    Convenience function to parse with field metadata.
    
    Args:
        conditions: Condition text mapping
        pattern: Criteria pattern
        field_metadata: Field label → API name mapping
    
    Returns:
        Parsed and optimized JSON criteria
    """
    parser = EnhancedZohoConditionParser(field_metadata)
    return parser.parse_and_optimize(conditions, pattern)
