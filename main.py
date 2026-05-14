# main.py
"""
Synthetic CDR Generator - Main Entry Point
Usage: python main.py --num-subscribers 10000 --days 90 --output data/synthetic_cdrs.parquet
"""

import click
import pandas as pd
import numpy as np
from pathlib import Path
import time
import json

from src.data_generator import SyntheticCDRGenerator
from src.privacy_safeguards import PrivacySafeguard
from src.validation import CDRValidator
from src.visualization import CDRVisualizer

@click.command()
@click.option('--num-subscribers', default=10000, help='Number of subscribers to generate')
@click.option('--days', default=90, help='Number of days of data')
@click.option('--output', default='data/synthetic_cdrs.parquet', help='Output file path')
@click.option('--privacy', is_flag=True, default=True, help='Apply privacy safeguards')
@click.option('--visualize', is_flag=True, default=True, help='Generate visualizations')
def main(num_subscribers, days, output, privacy, visualize):
    """Generate synthetic CDR dataset with telecom patterns"""
    
    print("=" * 60)
    print("SYNTHETIC CDR GENERATOR")
    print("=" * 60)
    print(f"Parameters: {num_subscribers} subscribers, {days} days")
    print(f"Privacy safeguards: {'ON' if privacy else 'OFF'}")
    print(f"Output file: {output}")
    print("-" * 60)
    
   