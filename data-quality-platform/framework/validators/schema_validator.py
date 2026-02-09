"""
Schema Validator

Validates data schema including data types, column presence, and structure
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class DataType(Enum):
    """Supported data types"""
    STRING = 'string'
    INTEGER = 'integer'
    FLOAT = 'float'
    BOOLEAN = 'boolean'
    DATETIME = 'datetime'
    DATE = 'date'
    TIMESTAMP = 'timestamp'
    CATEGORICAL = 'categorical'


@dataclass
class ValidationResult:
    """Result of a single validation"""
    validator_name: str
    column: Optional[str]
    passed: bool
    message: str
    details: Optional[Dict[str, Any]] = None
    severity: str = 'error'  # error, warning, info


@dataclass
class SchemaValidationReport:
    """Complete schema validation report"""
    dataset_name: str
    total_validations: int
    passed_validations: int
    failed_validations: int
    results: List[ValidationResult]
    
    @property
    def success(self) -> bool:
        """Check if all validations passed"""
        return self.failed_validations == 0
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate"""
        if self.total_validations == 0:
            return 0.0
        return (self.passed_validations / self.total_validations) * 100
    
    def get_failures(self) -> List[ValidationResult]:
        """Get all failed validations"""
        return [r for r in self.results if not r.passed]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'dataset_name': self.dataset_name,
            'total_validations': self.total_validations,
            'passed_validations': self.passed_validations,
            'failed_validations': self.failed_validations,
            'success_rate': round(self.success_rate, 2),
            'results': [
                {
                    'validator': r.validator_name,
                    'column': r.column,
                    'passed': r.passed,
                    'message': r.message,
                    'severity': r.severity
                }
                for r in self.results
            ]
        }


class SchemaValidator:
    """
    Validates DataFrame schema against defined expectations
    
    Example:
        validator = SchemaValidator()
        report = validator.validate(
            df=data,
            schema={
                'user_id': DataType.INTEGER,
                'email': DataType.STRING,
                'signup_date': DataType.DATETIME
            }
        )
    """
    
    def __init__(self):
        self.results: List[ValidationResult] = []
    
    def validate(
        self,
        df: pd.DataFrame,
        schema: Dict[str, Union[str, DataType]],
        dataset_name: str = 'dataset',
        strict: bool = False,
        allow_extra_columns: bool = True
    ) -> SchemaValidationReport:
        """
        Validate DataFrame against schema
        
        Args:
            df: DataFrame to validate
            schema: Dictionary mapping column names to expected types
            dataset_name: Name of the dataset for reporting
            strict: If True, data types must match exactly
            allow_extra_columns: If True, allow columns not in schema
        
        Returns:
            SchemaValidationReport with validation results
        """
        logger.info(f"Starting schema validation for {dataset_name}")
        self.results = []
        
        # Convert schema values to DataType enum if needed
        normalized_schema = {}
        for col, dtype in schema.items():
            if isinstance(dtype, str):
                normalized_schema[col] = DataType(dtype.lower())
            else:
                normalized_schema[col] = dtype
        
        # 1. Check for required columns
        self._validate_required_columns(df, normalized_schema)
        
        # 2. Check for extra columns
        if not allow_extra_columns:
            self._validate_no_extra_columns(df, normalized_schema)
        
        # 3. Validate data types for each column
        for column, expected_type in normalized_schema.items():
            if column in df.columns:
                self._validate_column_type(df, column, expected_type, strict)
        
        # 4. Check for duplicate column names
        self._validate_no_duplicate_columns(df)
        
        # Create report
        passed = sum(1 for r in self.results if r.passed)
        failed = len(self.results) - passed
        
        report = SchemaValidationReport(
            dataset_name=dataset_name,
            total_validations=len(self.results),
            passed_validations=passed,
            failed_validations=failed,
            results=self.results
        )
        
        logger.info(f"Schema validation complete: {passed}/{len(self.results)} passed")
        return report
    
    def _validate_required_columns(
        self,
        df: pd.DataFrame,
        schema: Dict[str, DataType]
    ):
        """Check that all required columns are present"""
        missing_columns = set(schema.keys()) - set(df.columns)
        
        if missing_columns:
            self.results.append(ValidationResult(
                validator_name='required_columns',
                column=None,
                passed=False,
                message=f"Missing required columns: {', '.join(missing_columns)}",
                details={'missing_columns': list(missing_columns)},
                severity='error'
            ))
        else:
            self.results.append(ValidationResult(
                validator_name='required_columns',
                column=None,
                passed=True,
                message="All required columns present"
            ))
    
    def _validate_no_extra_columns(
        self,
        df: pd.DataFrame,
        schema: Dict[str, DataType]
    ):
        """Check that no extra columns exist"""
        extra_columns = set(df.columns) - set(schema.keys())
        
        if extra_columns:
            self.results.append(ValidationResult(
                validator_name='no_extra_columns',
                column=None,
                passed=False,
                message=f"Unexpected columns found: {', '.join(extra_columns)}",
                details={'extra_columns': list(extra_columns)},
                severity='warning'
            ))
        else:
            self.results.append(ValidationResult(
                validator_name='no_extra_columns',
                column=None,
                passed=True,
                message="No unexpected columns"
            ))
    
    def _validate_column_type(
        self,
        df: pd.DataFrame,
        column: str,
        expected_type: DataType,
        strict: bool
    ):
        """Validate column data type"""
        actual_dtype = df[column].dtype
        
        # Type mapping
        type_checks = {
            DataType.STRING: self._is_string_type,
            DataType.INTEGER: self._is_integer_type,
            DataType.FLOAT: self._is_float_type,
            DataType.BOOLEAN: self._is_boolean_type,
            DataType.DATETIME: self._is_datetime_type,
            DataType.DATE: self._is_datetime_type,
            DataType.TIMESTAMP: self._is_datetime_type,
        }
        
        check_func = type_checks.get(expected_type)
        if not check_func:
            self.results.append(ValidationResult(
                validator_name='column_type',
                column=column,
                passed=False,
                message=f"Unknown expected type: {expected_type}",
                severity='error'
            ))
            return
        
        is_valid = check_func(actual_dtype, strict)
        
        if is_valid:
            self.results.append(ValidationResult(
                validator_name='column_type',
                column=column,
                passed=True,
                message=f"Column '{column}' has correct type: {expected_type.value}",
                details={'actual_type': str(actual_dtype)}
            ))
        else:
            self.results.append(ValidationResult(
                validator_name='column_type',
                column=column,
                passed=False,
                message=f"Column '{column}' type mismatch. Expected: {expected_type.value}, Got: {actual_dtype}",
                details={'expected_type': expected_type.value, 'actual_type': str(actual_dtype)},
                severity='error'
            ))
    
    def _validate_no_duplicate_columns(self, df: pd.DataFrame):
        """Check for duplicate column names"""
        duplicates = df.columns[df.columns.duplicated()].tolist()
        
        if duplicates:
            self.results.append(ValidationResult(
                validator_name='no_duplicate_columns',
                column=None,
                passed=False,
                message=f"Duplicate column names found: {', '.join(duplicates)}",
                details={'duplicate_columns': duplicates},
                severity='error'
            ))
        else:
            self.results.append(ValidationResult(
                validator_name='no_duplicate_columns',
                column=None,
                passed=True,
                message="No duplicate column names"
            ))
    
    @staticmethod
    def _is_string_type(dtype, strict: bool = False) -> bool:
        """Check if dtype is string/object"""
        return dtype == 'object' or dtype.name.startswith('str')
    
    @staticmethod
    def _is_integer_type(dtype, strict: bool = False) -> bool:
        """Check if dtype is integer"""
        return np.issubdtype(dtype, np.integer)
    
    @staticmethod
    def _is_float_type(dtype, strict: bool = False) -> bool:
        """Check if dtype is float"""
        if strict:
            return np.issubdtype(dtype, np.floating)
        else:
            # Allow integers to be considered floats in non-strict mode
            return np.issubdtype(dtype, np.number)
    
    @staticmethod
    def _is_boolean_type(dtype, strict: bool = False) -> bool:
        """Check if dtype is boolean"""
        return dtype == bool or dtype.name == 'bool'
    
    @staticmethod
    def _is_datetime_type(dtype, strict: bool = False) -> bool:
        """Check if dtype is datetime"""
        return np.issubdtype(dtype, np.datetime64) or dtype.name.startswith('datetime')
    
    def validate_naming_convention(
        self,
        df: pd.DataFrame,
        convention: str = 'snake_case'
    ) -> ValidationResult:
        """
        Validate column naming convention
        
        Args:
            df: DataFrame to validate
            convention: Naming convention (snake_case, camelCase, PascalCase)
        
        Returns:
            ValidationResult
        """
        import re
        
        patterns = {
            'snake_case': r'^[a-z][a-z0-9_]*$',
            'camelCase': r'^[a-z][a-zA-Z0-9]*$',
            'PascalCase': r'^[A-Z][a-zA-Z0-9]*$',
        }
        
        pattern = patterns.get(convention)
        if not pattern:
            return ValidationResult(
                validator_name='naming_convention',
                column=None,
                passed=False,
                message=f"Unknown naming convention: {convention}",
                severity='error'
            )
        
        invalid_names = []
        for col in df.columns:
            if not re.match(pattern, col):
                invalid_names.append(col)
        
        if invalid_names:
            return ValidationResult(
                validator_name='naming_convention',
                column=None,
                passed=False,
                message=f"Columns do not follow {convention} convention: {', '.join(invalid_names)}",
                details={'invalid_columns': invalid_names, 'convention': convention},
                severity='warning'
            )
        else:
            return ValidationResult(
                validator_name='naming_convention',
                column=None,
                passed=True,
                message=f"All columns follow {convention} convention"
            )


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Sample data
    data = pd.DataFrame({
        'user_id': [1, 2, 3, 4, 5],
        'email': ['user1@email.com', 'user2@email.com', 'user3@email.com', 'user4@email.com', 'user5@email.com'],
        'age': [25, 30, 35, 40, 45],
        'signup_date': pd.date_range('2024-01-01', periods=5),
        'is_active': [True, True, False, True, False]
    })
    
    # Define schema
    schema = {
        'user_id': DataType.INTEGER,
        'email': DataType.STRING,
        'age': DataType.INTEGER,
        'signup_date': DataType.DATETIME,
        'is_active': DataType.BOOLEAN
    }
    
    # Validate
    validator = SchemaValidator()
    report = validator.validate(df=data, schema=schema, dataset_name='users')
    
    # Print results
    print(f"\n{'='*60}")
    print(f"Schema Validation Report: {report.dataset_name}")
    print(f"{'='*60}")
    print(f"Total Validations: {report.total_validations}")
    print(f"Passed: {report.passed_validations}")
    print(f"Failed: {report.failed_validations}")
    print(f"Success Rate: {report.success_rate:.1f}%")
    print(f"{'='*60}\n")
    
    if not report.success:
        print("Failures:")
        for failure in report.get_failures():
            print(f"  ✗ {failure.validator_name}: {failure.message}")
