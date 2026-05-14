# src/validation.py
"""
Statistical validation to ensure synthetic data mimics real telecom patterns
"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List
import warnings
warnings.filterwarnings('ignore')

class CDRValidator:
    """Validate synthetic CDRs against expected telecom patterns"""
    
    def __init__(self, synthetic_df: pd.DataFrame):
        self.df = synthetic_df
        self.validation_results = {}
        
    def validate_distributions(self) -> Dict:
        """Validate key distributions match telecom expectations"""
        results = {}
        
        # Call duration distribution (should be log-normal)
        call_durations = self.df[self.df['call_duration_sec'] > 0]['call_duration_sec']
        log_durations = np.log(call_durations)
        _, p_value = stats.normaltest(log_durations)
        
        results['call_duration'] = {
            'is_log_normal': p_value > 0.01,
            'mean_duration_sec': call_durations.mean(),
            'median_duration_sec': call_durations.median(),
            'p_value': p_value
        }
        
        # Call volume by hour (should have peaks at 9 AM and 6 PM)
        if 'timestamp' in self.df.columns:
            self.df['hour'] = pd.to_datetime(self.df['timestamp']).dt.hour
            hour_dist = self.df['hour'].value_counts(normalize=True)
            
            # Check morning peak (8-10 AM)
            morning_peak = hour_dist.loc[8:10].sum()
            # Check evening peak (6-8 PM)
            evening_peak = hour_dist.loc[18:20].sum()
            
            results['hourly_pattern'] = {
                'morning_peak_ratio': float(morning_peak),
                'evening_peak_ratio': float(evening_peak),
                'has_realistic_peaks': morning_peak > 0.1 and evening_peak > 0.1
            }
        
        # Call type distribution
        call_type_dist = self.df['call_type'].value_counts(normalize=True)
        results['call_type'] = {
            'mobile_orig_ratio': float(call_type_dist.get('MOBILE_ORIG', 0)),
            'sms_ratio': float(call_type_dist.get('SMS', 0)),
            'data_session_ratio': float(call_type_dist.get('DATA_SESSION', 0)),
            'realistic': 0.5 < call_type_dist.get('MOBILE_ORIG', 0) < 0.8
        }
        
        # Data usage distribution (heavy tail)
        data_usage = self.df[self.df['data_usage_mb'] > 0]['data_usage_mb']
        data_percentiles = data_usage.quantile([0.5, 0.9, 0.99])
        
        results['data_usage'] = {
            'median_mb': float(data_percentiles[0.5]),
            'p90_mb': float(data_percentiles[0.9]),
            'p99_mb': float(data_percentiles[0.99]),
            'heavy_tail': data_percentiles[0.99] / data_percentiles[0.5] > 10
        }
        
        self.validation_results = results
        return results
    
    def validate_by_profile(self) -> pd.DataFrame:
        """Validate that different user profiles behave differently"""
        profile_stats = self.df.groupby('profile_type').agg({
            'call_duration_sec': ['mean', 'count'],
            'data_usage_mb': 'mean'
        }).round(2)
        
        # Business users should have shorter but more frequent calls
        business_calls = self.df[self.df['profile_type'] == 'business']['call_duration_sec'].mean()
        heavy_calls = self.df[self.df['profile_type'] == 'heavy_user']['call_duration_sec'].mean()
        
        profile_stats['validation'] = {
            'business_vs_heavy': business_calls < heavy_calls
        }
        
        return profile_stats
    
    def validate_temporal_consistency(self) -> Dict:
        """Ensure no future dates, valid hour ranges"""
        if 'timestamp' in self.df.columns:
            timestamps = pd.to_datetime(self.df['timestamp'])
            
            results = {
                'no_future_dates': (timestamps.max() <= pd.Timestamp.now()).item(),
                'valid_hours': all(0 <= h <= 23 for h in timestamps.dt.hour),
                'date_range_days': (timestamps.max() - timestamps.min()).days
            }
            return results
        return {}
    
    def generate_validation_report(self) -> Dict:
        """Generate comprehensive validation report"""
        dist_results = self.validate_distributions()
        temporal_results = self.validate_temporal_consistency()
        
        # Overall quality score (0-100)
        quality_checks = [
            dist_results.get('call_duration', {}).get('is_log_normal', False),
            dist_results.get('call_duration', {}).get('mean_duration_sec', 0) > 60,
            dist_results.get('hourly_pattern', {}).get('has_realistic_peaks', False),
            dist_results.get('call_type', {}).get('realistic', False),
            dist_results.get('data_usage', {}).get('heavy_tail', False),
            temporal_results.get('no_future_dates', False),
            temporal_results.get('valid_hours', False)
        ]
        
        quality_score = sum(quality_checks) / len(quality_checks) * 100
        
        report = {
            'quality_score': quality_score,
            'is_production_ready': quality_score > 70,
            'distribution_validation': dist_results,
            'temporal_validation': temporal_results,
            'warnings': []
        }
        
        if quality_score < 70:
            report['warnings'].append("Quality score below 70. Consider adjusting generation parameters.")
        
        return report