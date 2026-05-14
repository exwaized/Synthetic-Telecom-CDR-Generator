# src/privacy_safeguards.py
"""
Privacy preservation techniques for synthetic data
Implements differential privacy and k-anonymity
"""

import numpy as np
import pandas as pd
from typing import Tuple, Optional
import hashlib

class PrivacySafeguard:
    """Apply privacy protections to synthetic CDRs"""
    
    @staticmethod
    def apply_differential_privacy(df: pd.DataFrame, epsilon: float = 0.1, 
                                   sensitivity: float = 1.0) -> pd.DataFrame:
        """
        Add Laplacian noise to numerical columns for differential privacy
        
        Args:
            epsilon: Privacy budget (lower = more privacy)
            sensitivity: Maximum change a single record can cause
        """
        df_privacy = df.copy()
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numerical_cols:
            if col not in ['tenure_days']:  # Keep tenure as is
                scale = sensitivity / epsilon
                noise = np.random.laplace(0, scale, size=len(df))
                df_privacy[col] = df_privacy[col] + noise
                df_privacy[col] = df_privacy[col].clip(lower=0)  # No negative values
        
        return df_privacy
    
    @staticmethod
    def hash_identifiers(df: pd.DataFrame, columns: list = ['msisdn', 'subscriber_id']) -> pd.DataFrame:
        """Hash personally identifiable information (PII)"""
        df_hashed = df.copy()
        for col in columns:
            if col in df_hashed.columns:
                df_hashed[col] = df_hashed[col].apply(
                    lambda x: hashlib.sha256(str(x).encode()).hexdigest()[:16]
                )
        return df_hashed
    
    @staticmethod
    def apply_k_anonymity(df: pd.DataFrame, quasi_identifiers: list, k: int = 5) -> pd.DataFrame:
        """
        Ensure k-anonymity: each combination of quasi-identifiers appears at least k times
        Simple implementation: suppress records that violate k-anonymity
        """
        df_k = df.copy()
        # Generalize location to city level (already done)
        # Count frequencies
        freq = df_k.groupby(quasi_identifiers).size().reset_index(name='count')
        violating = freq[freq['count'] < k][quasi_identifiers]
        
        # Mark violating records for suppression
        if len(violating) > 0:
            merge_cols = quasi_identifiers
            df_k = df_k.merge(violating.assign(suppress=True), on=merge_cols, how='left')
            df_k = df_k[df_k['suppress'].isna()].drop('suppress', axis=1)
            
        print(f"k-Anonymity (k={k}): Retained {len(df_k)}/{len(df)} records")
        return df_k
    
    @staticmethod
    def add_synthetic_noise_geo(df: pd.DataFrame, noise_km: float = 0.5) -> pd.DataFrame:
        """Add noise to approximate location data"""
        # For demo, we just randomize tower assignment within same city
        df_geo = df.copy()
        cities = df['city'].unique()
        city_towers = {}
        for city in cities:
            city_towers[city] = [f"TWR_{city}_{i}" for i in range(5)]
        
        df_geo['tower_id'] = df_geo.apply(
            lambda row: np.random.choice(city_towers[row['city']]),
            axis=1
        )
        return df_geo
    
    @staticmethod
    def generate_privacy_report(df_original: pd.DataFrame, df_private: pd.DataFrame) -> dict:
        """Generate a privacy preservation report"""
        report = {
            'original_records': len(df_original),
            'final_records': len(df_private),
            'retention_rate': len(df_private) / len(df_original),
            'columns_hashed': ['msisdn', 'subscriber_id'],
            'differential_privacy_epsilon': 0.1,
            'k_anonymity_level': 5
        }
        
        # Check if any direct identifiers remain
        direct_identifiers = ['msisdn', 'subscriber_id']
        remaining_identifiers = [col for col in direct_identifiers if col in df_private.columns]
        report['remaining_direct_identifiers'] = remaining_identifiers
        
        return report