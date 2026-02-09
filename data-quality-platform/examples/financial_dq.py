"""
Complete Financial Data Quality Example

Demonstrates comprehensive data quality validation for financial data
including schema validation, business rules, profiling, and anomaly detection
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add framework to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from framework.validators.schema_validator import SchemaValidator, DataType
from framework.validators.business_validator import BusinessValidator, BusinessRule
from framework.profilers.quality_profiler import QualityProfiler

import logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def generate_sample_financial_data(n_records: int = 1000) -> pd.DataFrame:
    """Generate sample financial transaction data"""
    np.random.seed(42)
    
    # Generate dates
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    dates = pd.date_range(start=start_date, end=end_date, periods=n_records)
    
    # Generate transaction data
    data = {
        'transaction_id': [f'TXN{str(i).zfill(6)}' for i in range(1, n_records + 1)],
        'transaction_date': dates,
        'customer_id': np.random.randint(1000, 2000, n_records),
        'account_number': [f'ACC{str(np.random.randint(10000, 99999))}' for _ in range(n_records)],
        'transaction_type': np.random.choice(['DEBIT', 'CREDIT', 'TRANSFER'], n_records, p=[0.5, 0.4, 0.1]),
        'amount': np.abs(np.random.normal(500, 1000, n_records)),
        'currency': np.random.choice(['USD', 'EUR', 'GBP'], n_records, p=[0.7, 0.2, 0.1]),
        'status': np.random.choice(['COMPLETED', 'PENDING', 'FAILED'], n_records, p=[0.9, 0.07, 0.03]),
        'merchant_id': np.random.randint(100, 500, n_records),
        'category': np.random.choice(['RETAIL', 'FOOD', 'TRANSPORT', 'UTILITIES', 'ENTERTAINMENT'], n_records),
    }
    
    df = pd.DataFrame(data)
    
    # Introduce some quality issues for demonstration
    
    # 1. Missing values (5%)
    null_indices = np.random.choice(df.index, size=int(n_records * 0.05), replace=False)
    df.loc[null_indices, 'merchant_id'] = None
    
    # 2. Invalid amounts (2%)
    invalid_indices = np.random.choice(df.index, size=int(n_records * 0.02), replace=False)
    df.loc[invalid_indices, 'amount'] = -100  # Negative amounts
    
    # 3. Invalid status (1%)
    invalid_status_indices = np.random.choice(df.index, size=int(n_records * 0.01), replace=False)
    df.loc[invalid_status_indices, 'status'] = 'UNKNOWN'
    
    # 4. Future dates (0.5%)
    future_indices = np.random.choice(df.index, size=int(n_records * 0.005), replace=False)
    df.loc[future_indices, 'transaction_date'] = datetime.now() + timedelta(days=30)
    
    # 5. Duplicate transaction IDs (0.3%)
    dup_indices = np.random.choice(df.index[10:], size=int(n_records * 0.003), replace=False)
    df.loc[dup_indices, 'transaction_id'] = df.loc[:len(dup_indices)-1, 'transaction_id'].values
    
    return df


def run_financial_data_quality_checks():
    """Run comprehensive data quality checks on financial data"""
    
    print("\n" + "="*100)
    print("FINANCIAL DATA QUALITY VALIDATION SUITE")
    print("="*100 + "\n")
    
    # 1. Generate sample data
    logger.info("Step 1: Generating sample financial transaction data...")
    df = generate_sample_financial_data(n_records=1000)
    print(f"✓ Generated {len(df)} transaction records\n")
    
    # 2. Schema Validation
    print("-" * 100)
    print("STEP 2: SCHEMA VALIDATION")
    print("-" * 100)
    
    schema = {
        'transaction_id': DataType.STRING,
        'transaction_date': DataType.DATETIME,
        'customer_id': DataType.INTEGER,
        'account_number': DataType.STRING,
        'transaction_type': DataType.STRING,
        'amount': DataType.FLOAT,
        'currency': DataType.STRING,
        'status': DataType.STRING,
        'merchant_id': DataType.FLOAT,  # Float because it can have nulls
        'category': DataType.STRING,
    }
    
    schema_validator = SchemaValidator()
    schema_report = schema_validator.validate(
        df=df,
        schema=schema,
        dataset_name='financial_transactions'
    )
    
    print(f"\nSchema Validation Results:")
    print(f"  Total Checks: {schema_report.total_validations}")
    print(f"  Passed: {schema_report.passed_validations}")
    print(f"  Failed: {schema_report.failed_validations}")
    print(f"  Success Rate: {schema_report.success_rate:.1f}%")
    
    if not schema_report.success:
        print(f"\n  Failures:")
        for failure in schema_report.get_failures():
            print(f"    ✗ {failure.message}")
    else:
        print(f"  ✓ All schema validations passed!")
    
    # 3. Business Rules Validation
    print("\n" + "-" * 100)
    print("STEP 3: BUSINESS RULES VALIDATION")
    print("-" * 100)
    
    business_rules = [
        BusinessRule(
            name='transaction_id_unique',
            column='transaction_id',
            validator_type='unique',
            params={},
            description='Transaction IDs must be unique'
        ),
        BusinessRule(
            name='amount_positive',
            column='amount',
            validator_type='range',
            params={'min': 0, 'max': 1000000},
            description='Amount must be positive and under 1M'
        ),
        BusinessRule(
            name='valid_transaction_type',
            column='transaction_type',
            validator_type='in_set',
            params={'values': ['DEBIT', 'CREDIT', 'TRANSFER']},
            description='Transaction type must be valid'
        ),
        BusinessRule(
            name='valid_status',
            column='status',
            validator_type='in_set',
            params={'values': ['COMPLETED', 'PENDING', 'FAILED', 'CANCELLED']},
            description='Status must be valid'
        ),
        BusinessRule(
            name='valid_currency',
            column='currency',
            validator_type='in_set',
            params={'values': ['USD', 'EUR', 'GBP', 'JPY', 'CHF']},
            description='Currency must be supported'
        ),
        BusinessRule(
            name='no_future_dates',
            column='transaction_date',
            validator_type='date_range',
            params={'min_date': '2020-01-01', 'max_date': datetime.now()},
            description='Transaction date cannot be in the future'
        ),
        BusinessRule(
            name='customer_id_not_null',
            column='customer_id',
            validator_type='not_null',
            params={},
            severity='error',
            description='Customer ID is required'
        ),
    ]
    
    business_validator = BusinessValidator()
    business_results = business_validator.validate(df=df, rules=business_rules)
    
    print(f"\nBusiness Rules Validation Results:")
    print(f"  Total Rules: {business_results['total_rules']}")
    print(f"  Passed: {business_results['passed']}")
    print(f"  Failed: {business_results['failed']}")
    print(f"  Success Rate: {business_results['success_rate']:.1f}%\n")
    
    print(f"  Detailed Results:")
    for result in business_results['results']:
        status = "✓" if result['passed'] else "✗"
        severity_icon = "🔴" if result.get('severity') == 'error' else "🟡"
        
        print(f"  {status} {result['rule']}")
        print(f"     {result['message']}")
        
        if not result['passed']:
            if 'failure_count' in result:
                print(f"     {severity_icon} Failures: {result['failure_count']} ({result['failure_rate']:.2f}%)")
            if 'sample_failures' in result:
                print(f"     Sample values: {result['sample_failures'][:5]}")
        print()
    
    # 4. Data Quality Profiling
    print("-" * 100)
    print("STEP 4: DATA QUALITY PROFILING")
    print("-" * 100)
    
    profiler = QualityProfiler(
        completeness_threshold=95.0,
        uniqueness_threshold=90.0
    )
    
    profile = profiler.profile(
        df=df,
        dataset_name='financial_transactions'
    )
    
    print(f"\nData Quality Profile:")
    print(f"  Dataset: {profile.dataset_name}")
    print(f"  Profiled at: {profile.profiled_at.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Rows: {profile.row_count:,}")
    print(f"  Columns: {profile.column_count}")
    
    print(f"\n  Quality Scores:")
    print(f"    Overall Quality:  {profile.overall_quality_score:.1f}% {'✓' if profile.overall_quality_score >= 90 else '✗'}")
    print(f"    Completeness:     {profile.completeness_score:.1f}% {'✓' if profile.completeness_score >= 95 else '✗'}")
    print(f"    Uniqueness:       {profile.uniqueness_score:.1f}% {'✓' if profile.uniqueness_score >= 90 else '✗'}")
    print(f"    Validity:         {profile.validity_score:.1f}% {'✓' if profile.validity_score >= 95 else '✗'}")
    print(f"    Consistency:      {profile.consistency_score:.1f}% {'✓' if profile.consistency_score >= 90 else '✗'}")
    
    print(f"\n  Column-Level Quality:")
    for col_profile in profile.column_profiles:
        quality_icon = "✓" if col_profile.completeness_score >= 95 else "✗"
        print(f"    {quality_icon} {col_profile.column_name:20s} | Completeness: {col_profile.completeness_score:5.1f}% | Unique: {col_profile.unique_count:5d}")
    
    if profile.quality_issues:
        print(f"\n  Quality Issues Detected: {len(profile.quality_issues)}")
        for issue in profile.quality_issues:
            severity_map = {'high': '🔴', 'medium': '🟡', 'low': '🟢'}
            icon = severity_map.get(issue['severity'], '⚪')
            print(f"    {icon} [{issue['severity'].upper()}] {issue['message']}")
    
    # 5. Summary and Recommendations
    print("\n" + "=" * 100)
    print("SUMMARY AND RECOMMENDATIONS")
    print("=" * 100)
    
    total_issues = schema_report.failed_validations + business_results['failed'] + len(profile.quality_issues)
    
    print(f"\n📊 Overall Assessment:")
    print(f"  Total Issues Found: {total_issues}")
    print(f"  Schema Issues: {schema_report.failed_validations}")
    print(f"  Business Rule Violations: {business_results['failed']}")
    print(f"  Data Quality Issues: {len(profile.quality_issues)}")
    print(f"  Overall Quality Score: {profile.overall_quality_score:.1f}%")
    
    print(f"\n💡 Recommendations:")
    
    if schema_report.failed_validations > 0:
        print(f"  1. Fix schema violations before proceeding to production")
    
    if business_results['failed'] > 0:
        critical_failures = [r for r in business_results['results'] 
                            if not r['passed'] and r.get('severity') == 'error']
        if critical_failures:
            print(f"  2. Address {len(critical_failures)} critical business rule violations immediately")
    
    if profile.completeness_score < 95:
        print(f"  3. Investigate and remediate missing data (completeness: {profile.completeness_score:.1f}%)")
    
    if any(issue['severity'] == 'high' for issue in profile.quality_issues):
        print(f"  4. High-severity quality issues require immediate attention")
    
    if profile.overall_quality_score >= 90:
        print(f"\n✅ Data quality is acceptable for production use")
    else:
        print(f"\n⚠️  Data quality needs improvement before production deployment")
    
    print(f"\n{'='*100}\n")
    
    return {
        'schema_report': schema_report,
        'business_results': business_results,
        'quality_profile': profile
    }


if __name__ == "__main__":
    results = run_financial_data_quality_checks()
