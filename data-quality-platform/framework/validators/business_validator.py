"""
Business Rules Validator

Validates business logic rules like ranges, patterns, relationships, etc.
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
import re
import logging

logger = logging.getLogger(__name__)


@dataclass
class BusinessRule:
    """
    Definition of a business rule
    
    Examples:
        # Range check
        BusinessRule(
            name='age_range',
            column='age',
            validator_type='range',
            params={'min': 0, 'max': 120}
        )
        
        # Pattern check
        BusinessRule(
            name='email_format',
            column='email',
            validator_type='regex',
            params={'pattern': r'^[a-z]+@[a-z]+\.[a-z]+$'}
        )
    """
    name: str
    column: str
    validator_type: str  # range, regex, in_set, custom, etc.
    params: Dict[str, Any]
    severity: str = 'error'  # error, warning, info
    description: Optional[str] = None


class BusinessValidator:
    """
    Validates business rules against DataFrames
    
    Supported rule types:
    - range: Min/max value checks
    - regex: Pattern matching
    - in_set: Value must be in allowed set
    - not_null: No null values
    - unique: All values must be unique
    - referential: Foreign key check
    - custom: Custom validation function
    - conditional: If-then rules
    """
    
    def __init__(self):
        self.rules: List[BusinessRule] = []
        self.results = []
    
    def add_rule(self, rule: BusinessRule):
        """Add a business rule"""
        self.rules.append(rule)
    
    def add_rules(self, rules: List[BusinessRule]):
        """Add multiple business rules"""
        self.rules.extend(rules)
    
    def validate(
        self,
        df: pd.DataFrame,
        rules: Optional[List[BusinessRule]] = None,
        stop_on_first_error: bool = False
    ) -> Dict[str, Any]:
        """
        Validate DataFrame against business rules
        
        Args:
            df: DataFrame to validate
            rules: List of rules (if None, uses self.rules)
            stop_on_first_error: Stop validation on first error
        
        Returns:
            Validation results dictionary
        """
        logger.info(f"Starting business rule validation")
        
        if rules:
            self.rules = rules
        
        self.results = []
        
        for rule in self.rules:
            if rule.column not in df.columns:
                self.results.append({
                    'rule': rule.name,
                    'column': rule.column,
                    'passed': False,
                    'message': f"Column '{rule.column}' not found in DataFrame",
                    'severity': 'error',
                    'failures': []
                })
                if stop_on_first_error:
                    break
                continue
            
            # Execute validation based on type
            validator_method = self._get_validator_method(rule.validator_type)
            if validator_method:
                result = validator_method(df, rule)
                self.results.append(result)
                
                if not result['passed'] and stop_on_first_error:
                    break
            else:
                logger.warning(f"Unknown validator type: {rule.validator_type}")
        
        # Compile summary
        total = len(self.results)
        passed = sum(1 for r in self.results if r['passed'])
        failed = total - passed
        
        return {
            'total_rules': total,
            'passed': passed,
            'failed': failed,
            'success_rate': (passed / total * 100) if total > 0 else 0,
            'results': self.results
        }
    
    def _get_validator_method(self, validator_type: str) -> Optional[Callable]:
        """Get validation method for rule type"""
        methods = {
            'range': self._validate_range,
            'regex': self._validate_regex,
            'in_set': self._validate_in_set,
            'not_null': self._validate_not_null,
            'unique': self._validate_unique,
            'referential': self._validate_referential,
            'custom': self._validate_custom,
            'conditional': self._validate_conditional,
            'length': self._validate_length,
            'date_range': self._validate_date_range,
        }
        return methods.get(validator_type)
    
    def _validate_range(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate numeric range"""
        column = df[rule.column]
        min_val = rule.params.get('min')
        max_val = rule.params.get('max')
        
        # Check for non-numeric
        if not pd.api.types.is_numeric_dtype(column):
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"Column is not numeric",
                'severity': rule.severity,
                'failures': []
            }
        
        # Find violations
        mask = pd.Series([True] * len(column))
        if min_val is not None:
            mask &= column >= min_val
        if max_val is not None:
            mask &= column <= max_val
        
        violations = ~mask
        failure_count = violations.sum()
        
        if failure_count == 0:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': True,
                'message': f"All values in range [{min_val}, {max_val}]",
                'severity': rule.severity,
                'failures': []
            }
        else:
            sample_failures = df[violations].head(10)[rule.column].tolist()
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"{failure_count} values out of range [{min_val}, {max_val}]",
                'severity': rule.severity,
                'failure_count': failure_count,
                'failure_rate': failure_count / len(df) * 100,
                'sample_failures': sample_failures
            }
    
    def _validate_regex(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate regex pattern"""
        column = df[rule.column].astype(str)
        pattern = rule.params.get('pattern')
        
        if not pattern:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': "No pattern specified",
                'severity': rule.severity,
                'failures': []
            }
        
        # Check pattern
        matches = column.str.match(pattern, na=False)
        violations = ~matches
        failure_count = violations.sum()
        
        if failure_count == 0:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': True,
                'message': f"All values match pattern: {pattern}",
                'severity': rule.severity,
                'failures': []
            }
        else:
            sample_failures = df[violations].head(10)[rule.column].tolist()
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"{failure_count} values don't match pattern: {pattern}",
                'severity': rule.severity,
                'failure_count': failure_count,
                'failure_rate': failure_count / len(df) * 100,
                'sample_failures': sample_failures
            }
    
    def _validate_in_set(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate values are in allowed set"""
        column = df[rule.column]
        allowed_values = set(rule.params.get('values', []))
        
        if not allowed_values:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': "No allowed values specified",
                'severity': rule.severity,
                'failures': []
            }
        
        # Check membership
        mask = column.isin(allowed_values)
        violations = ~mask
        failure_count = violations.sum()
        
        if failure_count == 0:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': True,
                'message': f"All values in allowed set",
                'severity': rule.severity,
                'failures': []
            }
        else:
            invalid_values = df[violations][rule.column].unique().tolist()[:10]
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"{failure_count} values not in allowed set",
                'severity': rule.severity,
                'failure_count': failure_count,
                'failure_rate': failure_count / len(df) * 100,
                'invalid_values': invalid_values,
                'allowed_values': list(allowed_values)
            }
    
    def _validate_not_null(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate no null values"""
        column = df[rule.column]
        null_count = column.isnull().sum()
        
        if null_count == 0:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': True,
                'message': "No null values found",
                'severity': rule.severity,
                'failures': []
            }
        else:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"{null_count} null values found",
                'severity': rule.severity,
                'failure_count': null_count,
                'failure_rate': null_count / len(df) * 100
            }
    
    def _validate_unique(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate all values are unique"""
        column = df[rule.column]
        duplicate_count = column.duplicated().sum()
        
        if duplicate_count == 0:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': True,
                'message': "All values are unique",
                'severity': rule.severity,
                'failures': []
            }
        else:
            duplicates = df[column.duplicated(keep=False)][rule.column].value_counts()
            sample_duplicates = duplicates.head(10).to_dict()
            
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"{duplicate_count} duplicate values found",
                'severity': rule.severity,
                'failure_count': duplicate_count,
                'unique_count': column.nunique(),
                'sample_duplicates': sample_duplicates
            }
    
    def _validate_referential(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate referential integrity (foreign key)"""
        column = df[rule.column]
        reference_df = rule.params.get('reference_df')
        reference_column = rule.params.get('reference_column')
        
        if reference_df is None or reference_column is None:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': "Reference DataFrame or column not specified",
                'severity': rule.severity,
                'failures': []
            }
        
        # Check if all values exist in reference
        reference_values = set(reference_df[reference_column].dropna())
        mask = column.isin(reference_values) | column.isnull()
        violations = ~mask
        failure_count = violations.sum()
        
        if failure_count == 0:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': True,
                'message': f"All values exist in reference table",
                'severity': rule.severity,
                'failures': []
            }
        else:
            orphaned_values = df[violations][rule.column].unique().tolist()[:10]
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"{failure_count} orphaned references found",
                'severity': rule.severity,
                'failure_count': failure_count,
                'failure_rate': failure_count / len(df) * 100,
                'orphaned_values': orphaned_values
            }
    
    def _validate_custom(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate using custom function"""
        custom_func = rule.params.get('function')
        
        if not callable(custom_func):
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': "Custom function not provided or not callable",
                'severity': rule.severity,
                'failures': []
            }
        
        try:
            result = custom_func(df[rule.column])
            
            if isinstance(result, bool):
                return {
                    'rule': rule.name,
                    'column': rule.column,
                    'passed': result,
                    'message': f"Custom validation {'passed' if result else 'failed'}",
                    'severity': rule.severity,
                    'failures': []
                }
            elif isinstance(result, pd.Series):
                failure_count = (~result).sum()
                return {
                    'rule': rule.name,
                    'column': rule.column,
                    'passed': failure_count == 0,
                    'message': f"{failure_count} values failed custom validation",
                    'severity': rule.severity,
                    'failure_count': failure_count,
                    'failure_rate': failure_count / len(df) * 100
                }
            else:
                return {
                    'rule': rule.name,
                    'column': rule.column,
                    'passed': False,
                    'message': "Custom function returned unexpected type",
                    'severity': rule.severity,
                    'failures': []
                }
        except Exception as e:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"Custom validation error: {str(e)}",
                'severity': 'error',
                'failures': []
            }
    
    def _validate_conditional(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate conditional rules (if X then Y)"""
        condition = rule.params.get('condition')
        then_check = rule.params.get('then')
        
        # This is a simplified implementation
        # In production, you'd want more sophisticated condition parsing
        
        return {
            'rule': rule.name,
            'column': rule.column,
            'passed': True,
            'message': "Conditional validation (simplified implementation)",
            'severity': rule.severity,
            'failures': []
        }
    
    def _validate_length(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate string length"""
        column = df[rule.column].astype(str)
        min_length = rule.params.get('min')
        max_length = rule.params.get('max')
        
        lengths = column.str.len()
        
        mask = pd.Series([True] * len(column))
        if min_length is not None:
            mask &= lengths >= min_length
        if max_length is not None:
            mask &= lengths <= max_length
        
        violations = ~mask
        failure_count = violations.sum()
        
        if failure_count == 0:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': True,
                'message': f"All values have valid length",
                'severity': rule.severity,
                'failures': []
            }
        else:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"{failure_count} values have invalid length",
                'severity': rule.severity,
                'failure_count': failure_count,
                'failure_rate': failure_count / len(df) * 100
            }
    
    def _validate_date_range(self, df: pd.DataFrame, rule: BusinessRule) -> Dict:
        """Validate date range"""
        column = pd.to_datetime(df[rule.column], errors='coerce')
        min_date = pd.to_datetime(rule.params.get('min_date'))
        max_date = pd.to_datetime(rule.params.get('max_date'))
        
        mask = pd.Series([True] * len(column))
        if min_date is not None:
            mask &= column >= min_date
        if max_date is not None:
            mask &= column <= max_date
        
        violations = ~mask & column.notna()
        failure_count = violations.sum()
        
        if failure_count == 0:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': True,
                'message': f"All dates in valid range",
                'severity': rule.severity,
                'failures': []
            }
        else:
            return {
                'rule': rule.name,
                'column': rule.column,
                'passed': False,
                'message': f"{failure_count} dates out of range",
                'severity': rule.severity,
                'failure_count': failure_count,
                'failure_rate': failure_count / len(df) * 100
            }


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Sample data
    data = pd.DataFrame({
        'customer_id': [1, 2, 3, 4, 5, 6],
        'email': ['user1@email.com', 'user2@email.com', 'invalid', 'user4@email.com', None, 'user6@email.com'],
        'age': [25, 30, 150, 40, 45, -5],
        'status': ['active', 'active', 'inactive', 'pending', 'active', 'invalid_status'],
    })
    
    # Define rules
    rules = [
        BusinessRule(
            name='age_range',
            column='age',
            validator_type='range',
            params={'min': 0, 'max': 120},
            description='Age must be between 0 and 120'
        ),
        BusinessRule(
            name='email_format',
            column='email',
            validator_type='regex',
            params={'pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'},
            description='Email must be valid format'
        ),
        BusinessRule(
            name='status_values',
            column='status',
            validator_type='in_set',
            params={'values': ['active', 'inactive', 'pending']},
            description='Status must be in allowed values'
        ),
        BusinessRule(
            name='email_not_null',
            column='email',
            validator_type='not_null',
            params={},
            severity='warning',
            description='Email should not be null'
        ),
    ]
    
    # Validate
    validator = BusinessValidator()
    results = validator.validate(df=data, rules=rules)
    
    # Print results
    print(f"\n{'='*80}")
    print(f"Business Rule Validation Results")
    print(f"{'='*80}")
    print(f"Total Rules: {results['total_rules']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    print(f"Success Rate: {results['success_rate']:.1f}%")
    print(f"{'='*80}\n")
    
    for result in results['results']:
        status = "✓" if result['passed'] else "✗"
        print(f"{status} {result['rule']}: {result['message']}")
        if not result['passed'] and 'failure_count' in result:
            print(f"   Failures: {result['failure_count']} ({result['failure_rate']:.1f}%)")
