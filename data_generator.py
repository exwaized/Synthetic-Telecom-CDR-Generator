# src/data_generator.py
"""
Synthetic CDR (Call Detail Record) Generator
Generates realistic telecom CDRs with configurable patterns
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from faker import Faker
import random
from tqdm import tqdm

fake = Faker()
Faker.seed(42)
np.random.seed(42)
random.seed(42)

@dataclass
class TelecomProfile:
    """Defines subscriber behavior patterns"""
    profile_type: str  # 'heavy_user', 'business', 'low_usage', 'roamer', 'data_lover'
    avg_calls_per_day: float
    avg_call_duration_sec: float
    sms_per_day: float
    avg_data_mb_per_day: float
    active_hours_start: int  # 0-23
    active_hours_end: int
    weekend_multiplier: float
    churn_risk: float  # 0-1 probability
    probability: float  # weight for sampling

# Define realistic subscriber profiles based on real telecom patterns
PROFILES = {
    'heavy_user': TelecomProfile(
        profile_type='heavy_user',
        avg_calls_per_day=25.0,
        avg_call_duration_sec=180.0,
        sms_per_day=15.0,
        avg_data_mb_per_day=3500.0,  # 3.5GB/day
        active_hours_start=8,
        active_hours_end=23,
        weekend_multiplier=1.2,
        churn_risk=0.15,
        probability=0.25
    ),
    'business': TelecomProfile(
        profile_type='business',
        avg_calls_per_day=45.0,
        avg_call_duration_sec=240.0,
        sms_per_day=8.0,
        avg_data_mb_per_day=2000.0,
        active_hours_start=9,
        active_hours_end=18,
        weekend_multiplier=0.3,
        churn_risk=0.05,
        probability=0.20
    ),
    'low_usage': TelecomProfile(
        profile_type='low_usage',
        avg_calls_per_day=3.0,
        avg_call_duration_sec=120.0,
        sms_per_day=2.0,
        avg_data_mb_per_day=150.0,
        active_hours_start=10,
        active_hours_end=21,
        weekend_multiplier=1.1,
        churn_risk=0.35,
        probability=0.30
    ),
    'roamer': TelecomProfile(
        profile_type='roamer',
        avg_calls_per_day=8.0,
        avg_call_duration_sec=90.0,
        sms_per_day=20.0,
        avg_data_mb_per_day=500.0,
        active_hours_start=0,
        active_hours_end=23,
        weekend_multiplier=1.5,
        churn_risk=0.25,
        probability=0.10
    ),
    'data_lover': TelecomProfile(
        profile_type='data_lover',
        avg_calls_per_day=10.0,
        avg_call_duration_sec=60.0,
        sms_per_day=30.0,
        avg_data_mb_per_day=8000.0,  # 8GB/day
        active_hours_start=12,
        active_hours_end=2,  # active till 2 AM
        weekend_multiplier=1.4,
        churn_risk=0.08,
        probability=0.15
    )
}

class SyntheticCDRGenerator:
    """
    Generates synthetic Call Detail Records with realistic patterns
    Preserves statistical properties of real telecom data
    """
    
    def __init__(self, num_subscribers: int = 10000, days_of_data: int = 90):
        self.num_subscribers = num_subscribers
        self.days_of_data = days_of_data
        self.subscribers = []
        self.cdr_records = []
        
        # Location hierarchy: Country -> State -> City -> Cell Tower
        self.locations = self._generate_location_hierarchy()
        
    def _generate_location_hierarchy(self) -> Dict:
        """Generate realistic location hierarchy with 25 cells"""
        cities = ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 
                  'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']
        
        towers = {}
        for city in cities:
            towers[city] = [f"TWR_{city}_{i}" for i in range(5)]  # 5 towers per city
        return {'cities': cities, 'towers': towers}
    
    def _generate_subscriber_profiles(self):
        """Assign behavior profiles to each subscriber"""
        profile_types = list(PROFILES.keys())
        profile_weights = [PROFILES[p].probability for p in profile_types]
        
        for sub_id in range(self.num_subscribers):
            profile = np.random.choice(profile_types, p=profile_weights)
            sub_profile = PROFILES[profile]
            
            # Add some individual variation
            individual_factor = np.random.normal(1.0, 0.15)
            individual_factor = np.clip(individual_factor, 0.6, 1.4)
            
            subscriber = {
                'subscriber_id': f"SUB_{sub_id:06d}",
                'profile_type': profile,
                'msisdn': fake.phone_number(),
                'home_city': np.random.choice(self.locations['cities']),
                'plan_type': np.random.choice(['prepaid', 'postpaid'], p=[0.65, 0.35]),
                'tenure_days': np.random.exponential(365),
                'avg_calls_per_day': max(1, sub_profile.avg_calls_per_day * individual_factor),
                'avg_call_duration': max(30, sub_profile.avg_call_duration_sec * individual_factor),
                'sms_per_day': max(1, sub_profile.sms_per_day * individual_factor),
                'avg_data_mb': max(50, sub_profile.avg_data_mb_per_day * individual_factor),
                'active_start': sub_profile.active_hours_start,
                'active_end': sub_profile.active_hours_end,
                'churn_risk': min(0.95, sub_profile.churn_risk * individual_factor)
            }
            self.subscribers.append(subscriber)
        
        return pd.DataFrame(self.subscribers)
    
    def _generate_time_pattern_weight(self, hour: int, dow: int, profile: Dict) -> float:
        """
        Generate call probability based on hour of day and day of week
        Simulates real human calling patterns
        """
        active_hours = range(profile['active_start'], profile['active_end'])
        
        # Base weight: active hours have higher probability
        if hour in active_hours:
            weight = 1.0
        else:
            weight = 0.15
        
        # Weekend adjustment
        is_weekend = dow >= 5  # Sat=5, Sun=6
        if is_weekend and profile['profile_type'] != 'business':
            weight *= 1.3
        elif is_weekend and profile['profile_type'] == 'business':
            weight *= 0.4
        
        # Rush hour boost (8-10 AM, 6-8 PM)
        if hour in [8, 9, 18, 19, 20]:
            weight *= 1.5
        
        # Late night penalty (11 PM - 6 AM)
        if hour >= 23 or hour <= 6:
            weight *= 0.2
            
        return weight
    
    def generate_cdrs(self) -> pd.DataFrame:
        """Generate the full CDR dataset"""
        print(f"Generating CDRs for {self.num_subscribers} subscribers over {self.days_of_data} days...")
        
        # First, generate subscriber profiles
        subscribers_df = self._generate_subscriber_profiles()
        
        cdr_list = []
        
        # For each subscriber, generate their CDRs
        for _, sub in tqdm(subscribers_df.iterrows(), total=len(subscribers_df), desc="Generating CDRs"):
            # Determine number of active days (some days they may have no activity)
            active_days_ratio = 1.0 - (sub['churn_risk'] * 0.3)
            active_days = int(self.days_of_data * active_days_ratio)
            
            # Randomly select which days they're active
            active_day_indices = np.random.choice(self.days_of_data, active_days, replace=False)
            
            for day_offset in active_day_indices:
                current_date = datetime(2024, 1, 1) + timedelta(days=day_offset)
                dow = current_date.weekday()
                
                # Generate calls for this day
                expected_calls = np.random.poisson(sub['avg_calls_per_day'])
                expected_calls = min(50, expected_calls)  # Cap at 50 calls/day
                
                for _ in range(expected_calls):
                    # Determine call time based on pattern weights
                    hour_weights = []
                    for hour in range(24):
                        weight = self._generate_time_pattern_weight(hour, dow, sub)
                        hour_weights.append(weight)
                    
                    hour_weights = np.array(hour_weights) / np.sum(hour_weights)
                    call_hour = np.random.choice(24, p=hour_weights)
                    call_minute = np.random.randint(0, 60)
                    call_second = np.random.randint(0, 60)
                    call_time = current_date.replace(hour=call_hour, minute=call_minute, second=call_second)
                    
                    # Call duration (log-normal distribution mimics real call durations)
                    duration = np.random.lognormal(
                        mean=np.log(sub['avg_call_duration']), 
                        sigma=0.7
                    )
                    duration = min(3600, max(5, int(duration)))  # Between 5 sec and 1 hour
                    
                    # Determine call type
                    call_type = np.random.choice(
                        ['MOBILE_ORIG', 'MOBILE_TERM', 'INTERNATIONAL', 'ROAMING'],
                        p=[0.7, 0.25, 0.03, 0.02]
                    )
                    
                    # Determine location (home city vs roaming)
                    if call_type == 'ROAMING':
                        other_cities = [c for c in self.locations['cities'] if c != sub['home_city']]
                        city = np.random.choice(other_cities)
                    else:
                        city = sub['home_city']
                    
                    tower = np.random.choice(self.locations['towers'][city])
                    
                    # Data usage for this call (some calls use VoLTE data)
                    data_used_mb = 0
                    if duration > 30 and np.random.random() > 0.7:
                        data_used_mb = duration * 0.5 * np.random.uniform(0.8, 1.2)
                    
                    cdr_record = {
                        'cdr_id': f"CDR_{len(cdr_list):010d}",
                        'subscriber_id': sub['subscriber_id'],
                        'msisdn': sub['msisdn'],
                        'timestamp': call_time,
                        'call_duration_sec': duration,
                        'call_type': call_type,
                        'tower_id': tower,
                        'city': city,
                        'data_usage_mb': round(data_used_mb, 2),
                        'profile_type': sub['profile_type'],
                        'plan_type': sub['plan_type'],
                        'tenure_days': sub['tenure_days']
                    }
                    cdr_list.append(cdr_record)
                
                # Generate SMS for this day
                expected_sms = np.random.poisson(sub['sms_per_day'])
                for _ in range(min(100, expected_sms)):
                    sms_time = call_time + timedelta(minutes=np.random.randint(1, 60))
                    cdr_record = {
                        'cdr_id': f"SMS_{len(cdr_list):010d}",
                        'subscriber_id': sub['subscriber_id'],
                        'msisdn': sub['msisdn'],
                        'timestamp': sms_time,
                        'call_duration_sec': 0,
                        'call_type': 'SMS',
                        'tower_id': np.random.choice(self.locations['towers'][sub['home_city']]),
                        'city': sub['home_city'],
                        'data_usage_mb': 0.01,  # SMS uses negligible data
                        'profile_type': sub['profile_type'],
                        'plan_type': sub['plan_type'],
                        'tenure_days': sub['tenure_days']
                    }
                    cdr_list.append(cdr_record)
                
                # Generate data session
                expected_data_mb = np.random.gamma(shape=2, scale=sub['avg_data_mb']/2)
                if expected_data_mb > 0:
                    data_session = {
                        'cdr_id': f"DATA_{len(cdr_list):010d}",
                        'subscriber_id': sub['subscriber_id'],
                        'msisdn': sub['msisdn'],
                        'timestamp': call_time + timedelta(minutes=np.random.randint(5, 120)),
                        'call_duration_sec': 0,
                        'call_type': 'DATA_SESSION',
                        'tower_id': np.random.choice(self.locations['towers'][sub['home_city']]),
                        'city': sub['home_city'],
                        'data_usage_mb': round(expected_data_mb, 2),
                        'profile_type': sub['profile_type'],
                        'plan_type': sub['plan_type'],
                        'tenure_days': sub['tenure_days']
                    }
                    cdr_list.append(data_session)
        
        cdr_df = pd.DataFrame(cdr_list)
        print(f"Generated {len(cdr_df)} CDR records")
        return cdr_df