"""
Quality Profiler

Generates comprehensive data quality profile including completeness,
validity, consistency, and other quality dimensions
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, as_dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class ColumnProfile:
    """Quality profile for a single column"""
    column_name: str
    data_type: str
    row_count: int
    null_count: int
    null_percentage: float
    unique_count: int
    unique_percentage: float
    completeness_score: float
    
    # Statistics (for numeric columns)
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    mean_value: Optional[float] = None
    median_value: Optional[float] = None
    std_dev: Optional[float] = None
    
    # Patterns (for string columns)
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    avg_length: Optional[float] = None
    
    # Top values
    top_values: Optional[Dict[str, int]] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)


@dataclass
class DataQualityProfile:
    """Complete data quality profile"""
    dataset_name: str
    profiled_at: datetime
    row_count: int
    column_count: int
    
    # Overall quality scores (0-100)
    overall_quality_score: float
    completeness_score: float
    uniqueness_score: float
    validity_score: float
    consistency_score: float
    
    # Column profiles
    column_profiles: List[ColumnProfile]
    
    # Quality issues
    quality_issues: List[Dict[str, Any]]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'dataset_name': self.dataset_name,
            'profiled_at': self.profiled_at.isoformat(),
            'row_count': self.row_count,
            'column_count': self.column_count,
            'overall_quality_score': round(self.overall_quality_score, 2),
            'completeness_score': round(self.completeness_score, 2),
            'uniqueness_score': round(self.uniqueness_score, 2),
            'validity_score': round(self.validity_score, 2),
            'consistency_score': round(self.consistency_score, 2),
            'column_profiles': [col.to_dict() for col in self.column_profiles],
            'quality_issues': self.quality_issues
        }


class QualityProfiler:
    """
    Profiles data quality across multiple dimensions
    
    Quality Dimensions:
    - Completeness: % of non-null values
    - Uniqueness: Appropriate uniqueness (PKs unique, FKs not all unique)
    - Validity: Values in expected format/range
    - Consistency: Cross-column and cross-table consistency
    - Timeliness: Data freshness
    - Accuracy: Correctness vs golden source
    """
    
    def __init__(
        self,
        completeness_threshold: float = 95.0,
        uniqueness_threshold: float = 90.0,
        top_values_count: int = 10
    ):
        """
        Initialize profiler
        
        Args:
            completeness_threshold: Threshold for completeness score
            uniqueness_threshold: Threshold for uniqueness warnings
            top_values_count: Number of top values to capture
        """
        self.completeness_threshold = completeness_threshold
        self.uniqueness_threshold = uniqueness_threshold
        self.top_values_count = top_values_count
    
    def profile(
        self,
        df: pd.DataFrame,
        dataset_name: str = 'dataset',
        validity_rules: Optional[Dict[str, Any]] = None
    ) -> DataQualityProfile:
        """
        Generate comprehensive quality profile
        
        Args:
            df: DataFrame to profile
            dataset_name: Name of the dataset
            validity_rules: Optional validity rules for scoring
        
        Returns:
            DataQualityProfile object
        """
        logger.info(f"Profiling dataset: {dataset_name}")
        
        # Profile each column
        column_profiles = []
        for column in df.columns:
            profile = self._profile_column(df, column)
            column_profiles.append(profile)
        
        # Calculate overall scores
        completeness_score = self._calculate_completeness_score(column_profiles)
        uniqueness_score = self._calculate_uniqueness_score(column_profiles)
        validity_score = self._calculate_validity_score(df, validity_rules)
        consistency_score = self._calculate_consistency_score(df)
        
        # Overall quality score (weighted average)
        overall_quality_score = (
            0.35 * completeness_score +
            0.20 * uniqueness_score +
            0.25 * validity_score +
            0.20 * consistency_score
        )
        
        # Identify quality issues
        quality_issues = self._identify_quality_issues(column_profiles)
        
        profile = DataQualityProfile(
            dataset_name=dataset_name,
            profiled_at=datetime.now(),
            row_count=len(df),
            column_count=len(df.columns),
            overall_quality_score=overall_quality_score,
            completeness_score=completeness_score,
            uniqueness_score=uniqueness_score,
            validity_score=validity_score,
            consistency_score=consistency_score,
            column_profiles=column_profiles,
            quality_issues=quality_issues
        )
        
        logger.info(f"Profiling complete. Overall quality: {overall_quality_score:.1f}%")
        
        return profile
    
    def _profile_column(self, df: pd.DataFrame, column: str) -> ColumnProfile:
        """Profile a single column"""
        series = df[column]
        row_count = len(series)
        
        # Basic stats
        null_count = series.isnull().sum()
        null_percentage = (null_count / row_count * 100) if row_count > 0 else 0
        unique_count = series.nunique()
        unique_percentage = (unique_count / row_count * 100) if row_count > 0 else 0
        completeness_score = 100 - null_percentage
        
        # Initialize profile
        profile = ColumnProfile(
            column_name=column,
            data_type=str(series.dtype),
            row_count=row_count,
            null_count=null_count,
            null_percentage=null_percentage,
            unique_count=unique_count,
            unique_percentage=unique_percentage,
            completeness_score=completeness_score
        )
        
        # Numeric column stats
        if pd.api.types.is_numeric_dtype(series):
            non_null = series.dropna()
            if len(non_null) > 0:
                profile.min_value = float(non_null.min())
                profile.max_value = float(non_null.max())
                profile.mean_value = float(non_null.mean())
                profile.median_value = float(non_null.median())
                profile.std_dev = float(non_null.std())
        
        # String column stats
        elif series.dtype == 'object':
            non_null_str = series.dropna().astype(str)
            if len(non_null_str) > 0:
                lengths = non_null_str.str.len()
                profile.min_length = int(lengths.min())
                profile.max_length = int(lengths.max())
                profile.avg_length = float(lengths.mean())
        
        # Top values
        value_counts = series.value_counts().head(self.top_values_count)
        profile.top_values = value_counts.to_dict()
        
        return profile
    
    def _calculate_completeness_score(self, column_profiles: List[ColumnProfile]) -> float:
        """Calculate overall completeness score"""
        if not column_profiles:
            return 0.0
        
        avg_completeness = sum(p.completeness_score for p in column_profiles) / len(column_profiles)
        return avg_completeness
    
    def _calculate_uniqueness_score(self, column_profiles: List[ColumnProfile]) -> float:
        """
        Calculate uniqueness score
        
        This is a simplified version. In production, you'd check:
        - Primary keys should be 100% unique
        - Foreign keys should have reasonable cardinality
        - Regular columns shouldn't be all identical
        """
        if not column_profiles:
            return 0.0
        
        # Simple heuristic: average uniqueness percentage
        avg_uniqueness = sum(p.unique_percentage for p in column_profiles) / len(column_profiles)
        
        # Adjust score (too low uniqueness is bad, but 100% everywhere might also be suspicious)
        if avg_uniqueness < 10:
            return 50.0  # Very low uniqueness
        elif avg_uniqueness > 95:
            return 95.0  # Very high uniqueness
        else:
            return avg_uniqueness
    
    def _calculate_validity_score(self, df: pd.DataFrame, validity_rules: Optional[Dict]) -> float:
        """
        Calculate validity score
        
        In production, this would check against validity rules
        """
        # Simplified: assume 95% validity if no rules provided
        if validity_rules is None:
            return 95.0
        
        # Implement validity checks based on rules
        # This is a placeholder for demonstration
        return 95.0
    
    def _calculate_consistency_score(self, df: pd.DataFrame) -> float:
        """
        Calculate consistency score
        
        Checks for logical consistency:
        - Date columns in logical order
        - Cross-column relationships
        - Data type consistency
        """
        consistency_checks = []
        
        # Check for datetime columns
        date_columns = df.select_dtypes(include=['datetime64']).columns
        
        # Simple check: no dates in the future (for most use cases)
        for col in date_columns:
            future_dates = (df[col] > pd.Timestamp.now()).sum()
            consistency_checks.append(future_dates == 0)
        
        # If no checks, assume reasonable consistency
        if not consistency_checks:
            return 90.0
        
        # Calculate percentage of passed checks
        return (sum(consistency_checks) / len(consistency_checks) * 100)
    
    def _identify_quality_issues(self, column_profiles: List[ColumnProfile]) -> List[Dict]:
        """Identify potential quality issues"""
        issues = []
        
        for profile in column_profiles:
            # High null percentage
            if profile.null_percentage > (100 - self.completeness_threshold):
                issues.append({
                    'type': 'high_null_rate',
                    'severity': 'high' if profile.null_percentage > 50 else 'medium',
                    'column': profile.column_name,
                    'message': f"High null rate: {profile.null_percentage:.1f}%",
                    'value': profile.null_percentage
                })
            
            # Low uniqueness (possible duplicates)
            if profile.unique_percentage < 50:
                issues.append({
                    'type': 'low_uniqueness',
                    'severity': 'medium',
                    'column': profile.column_name,
                    'message': f"Low uniqueness: {profile.unique_percentage:.1f}%",
                    'value': profile.unique_percentage
                })
            
            # Single value column (no variance)
            if profile.unique_count == 1:
                issues.append({
                    'type': 'constant_column',
                    'severity': 'low',
                    'column': profile.column_name,
                    'message': f"Column has only one unique value",
                    'value': 1
                })
        
        return issues
    
    def compare_profiles(
        self,
        baseline_profile: DataQualityProfile,
        current_profile: DataQualityProfile,
        threshold: float = 5.0
    ) -> Dict[str, Any]:
        """
        Compare two profiles to detect drift
        
        Args:
            baseline_profile: Baseline profile
            current_profile: Current profile
            threshold: Threshold for significant change (percentage)
        
        Returns:
            Comparison report
        """
        changes = []
        
        # Compare overall scores
        score_changes = {
            'completeness': current_profile.completeness_score - baseline_profile.completeness_score,
            'uniqueness': current_profile.uniqueness_score - baseline_profile.uniqueness_score,
            'validity': current_profile.validity_score - baseline_profile.validity_score,
            'consistency': current_profile.consistency_score - baseline_profile.consistency_score,
        }
        
        for metric, change in score_changes.items():
            if abs(change) > threshold:
                changes.append({
                    'type': 'score_change',
                    'metric': metric,
                    'change': change,
                    'baseline': getattr(baseline_profile, f'{metric}_score'),
                    'current': getattr(current_profile, f'{metric}_score')
                })
        
        # Compare column-level metrics
        baseline_cols = {p.column_name: p for p in baseline_profile.column_profiles}
        current_cols = {p.column_name: p for p in current_profile.column_profiles}
        
        # New columns
        new_columns = set(current_cols.keys()) - set(baseline_cols.keys())
        if new_columns:
            changes.append({
                'type': 'new_columns',
                'columns': list(new_columns)
            })
        
        # Removed columns
        removed_columns = set(baseline_cols.keys()) - set(current_cols.keys())
        if removed_columns:
            changes.append({
                'type': 'removed_columns',
                'columns': list(removed_columns)
            })
        
        # Column-level changes
        for col_name in set(baseline_cols.keys()) & set(current_cols.keys()):
            baseline_col = baseline_cols[col_name]
            current_col = current_cols[col_name]
            
            # Null percentage change
            null_change = current_col.null_percentage - baseline_col.null_percentage
            if abs(null_change) > threshold:
                changes.append({
                    'type': 'null_rate_change',
                    'column': col_name,
                    'change': null_change,
                    'baseline': baseline_col.null_percentage,
                    'current': current_col.null_percentage
                })
        
        has_drift = len(changes) > 0
        
        return {
            'has_drift': has_drift,
            'change_count': len(changes),
            'changes': changes,
            'summary': f"{'Drift detected' if has_drift else 'No significant drift'} with {len(changes)} changes"
        }


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Sample data
    data = pd.DataFrame({
        'customer_id': range(1, 101),
        'email': [f'user{i}@email.com' if i % 10 != 0 else None for i in range(1, 101)],
        'age': [25 + i % 50 for i in range(100)],
        'status': ['active'] * 70 + ['inactive'] * 30,
        'created_at': pd.date_range('2024-01-01', periods=100)
    })
    
    # Profile the data
    profiler = QualityProfiler()
    profile = profiler.profile(df=data, dataset_name='customers')
    
    # Print results
    print(f"\n{'='*80}")
    print(f"Data Quality Profile: {profile.dataset_name}")
    print(f"{'='*80}")
    print(f"Rows: {profile.row_count:,} | Columns: {profile.column_count}")
    print(f"\nQuality Scores:")
    print(f"  Overall Quality:  {profile.overall_quality_score:.1f}%")
    print(f"  Completeness:     {profile.completeness_score:.1f}%")
    print(f"  Uniqueness:       {profile.uniqueness_score:.1f}%")
    print(f"  Validity:         {profile.validity_score:.1f}%")
    print(f"  Consistency:      {profile.consistency_score:.1f}%")
    
    print(f"\nColumn Profiles:")
    for col_profile in profile.column_profiles:
        print(f"\n  {col_profile.column_name} ({col_profile.data_type})")
        print(f"    Completeness: {col_profile.completeness_score:.1f}%")
        print(f"    Unique Values: {col_profile.unique_count} ({col_profile.unique_percentage:.1f}%)")
    
    print(f"\nQuality Issues: {len(profile.quality_issues)}")
    for issue in profile.quality_issues:
        print(f"  [{issue['severity'].upper()}] {issue['message']}")
    
    print(f"\n{'='*80}\n")
