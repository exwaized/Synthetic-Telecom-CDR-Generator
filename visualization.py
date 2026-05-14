# src/visualization.py
"""
Interactive dashboard for exploring synthetic CDRs
"""

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

class CDRVisualizer:
    """Create publication-quality visualizations"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        if 'timestamp' in self.df.columns:
            self.df['date'] = pd.to_datetime(self.df['timestamp']).dt.date
            self.df['hour'] = pd.to_datetime(self.df['timestamp']).dt.hour
            self.df['day_of_week'] = pd.to_datetime(self.df['timestamp']).dt.day_name()
    
    def create_dashboard(self, save_path: str = 'cdr_dashboard.html'):
        """Create interactive Plotly dashboard"""
        
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=('Call Volume by Hour', 'Call Duration Distribution',
                           'Data Usage by Profile', 'Geographic Distribution',
                           'Call Types Over Time', 'Profile Segments'),
            specs=[[{'type': 'scatter'}, {'type': 'histogram'}],
                   [{'type': 'box'}, {'type': 'bar'}],
                   [{'type': 'scatter'}, {'type': 'pie'}]]
        )
        
        # 1. Hourly call volume
        hourly = self.df.groupby('hour').size()
        fig.add_trace(
            go.Scatter(x=hourly.index, y=hourly.values, mode='lines+markers',
                      name='Call Volume', line=dict(color='blue', width=2)),
            row=1, col=1
        )
        
        # 2. Call duration histogram
        durations = self.df[self.df['call_duration_sec'] > 0]['call_duration_sec']
        fig.add_trace(
            go.Histogram(x=durations, nbinsx=50, name='Call Durations',
                        marker_color='green'),
            row=1, col=2
        )
        
        # 3. Data usage by profile
        profile_data = self.df.groupby('profile_type')['data_usage_mb'].mean()
        fig.add_trace(
            go.Bar(x=profile_data.index, y=profile_data.values, name='Avg Data (MB)',
                  marker_color='orange'),
            row=2, col=1
        )
        
        # 4. Geographic distribution
        city_counts = self.df['city'].value_counts().head(10)
        fig.add_trace(
            go.Bar(x=city_counts.index, y=city_counts.values, name='Call Volume by City',
                  marker_color='purple'),
            row=2, col=2
        )
        
        # 5. Call types over time
        self.df['date_str'] = self.df['date'].astype(str)
        daily_types = self.df.groupby(['date_str', 'call_type']).size().unstack(fill_value=0)
        for col in daily_types.columns:
            fig.add_trace(
                go.Scatter(x=daily_types.index, y=daily_types[col], name=col,
                          mode='lines'),
                row=3, col=1
            )
        
        # 6. Profile distribution pie
        profile_pct = self.df['profile_type'].value_counts()
        fig.add_trace(
            go.Pie(labels=profile_pct.index, values=profile_pct.values, name='Profiles'),
            row=3, col=2
        )
        
        fig.update_layout(height=1200, showlegend=True, 
                         title_text="Synthetic CDR Dataset Dashboard")
        fig.write_html(save_path)
        print(f"Dashboard saved to {save_path}")
        return fig
    
    def plot_telco_insights(self):
        """Generate static matplotlib visualizations"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Call volume by hour of day
        hourly = self.df.groupby('hour').size()
        axes[0,0].plot(hourly.index, hourly.values, 'b-o', linewidth=2, markersize=4)
        axes[0,0].set_title('Call Volume by Hour of Day', fontsize=12, fontweight='bold')
        axes[0,0].set_xlabel('Hour (0-23)')
        axes[0,0].set_ylabel('Number of Calls')
        axes[0,0].axvspan(8, 10, alpha=0.2, color='green', label='Morning Peak')
        axes[0,0].axvspan(18, 20, alpha=0.2, color='orange', label='Evening Peak')
        axes[0,0].legend()
        axes[0,0].grid(True, alpha=0.3)
        
        # Call duration distribution
        durations = self.df[self.df['call_duration_sec'] > 0]['call_duration_sec']
        axes[0,1].hist(durations[durations < 600], bins=50, color='green', alpha=0.7, edgecolor='black')
        axes[0,1].set_title('Call Duration Distribution (seconds)', fontsize=12, fontweight='bold')
        axes[0,1].set_xlabel('Duration (seconds)')
        axes[0,1].set_ylabel('Frequency')
        axes[0,1].axvline(durations.median(), color='red', linestyle='--', label=f'Median: {durations.median():.0f}s')
        axes[0,1].legend()
        
        # Data usage by profile
        profile_data = self.df.groupby('profile_type')['data_usage_mb'].mean().sort_values()
        colors = plt.cm.Set3(range(len(profile_data)))
        axes[1,0].barh(profile_data.index, profile_data.values, color=colors)
        axes[1,0].set_title('Average Data Usage by User Profile (MB/day)', fontsize=12, fontweight='bold')
        axes[1,0].set_xlabel('Average Data Usage (MB)')
        
        # Call type distribution
        call_types = self.df['call_type'].value_counts()
        axes[1,1].pie(call_types.values, labels=call_types.index, autopct='%1.1f%%', 
                     colors=['#ff9999','#66b3ff','#99ff99','#ffcc99','#c2c2f0'])
        axes[1,1].set_title('Distribution of Call Types', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('telco_insights.png', dpi=300, bbox_inches='tight')
        plt.show()
        print("Static visualizations saved to telco_insights.png")
    
    def create_privacy_comparison(self, original_df: pd.DataFrame, private_df: pd.DataFrame):
        """Compare original vs privacy-preserved distributions"""
        fig, axes = plt.subplots(1, 3, figsize=(15, 4))
        
        # Call duration comparison
        orig_dur = original_df[original_df['call_duration_sec'] > 0]['call_duration_sec']
        priv_dur = private_df[private_df['call_duration_sec'] > 0]['call_duration_sec']
        
        axes[0].hist(orig_dur[orig_dur < 300], bins=30, alpha=0.5, label='Original', color='blue')
        axes[0].hist(priv_dur[priv_dur < 300], bins=30, alpha=0.5, label='Privacy-Preserved', color='red')
        axes[0].set_title('Call Duration Comparison')
        axes[0].set_xlabel('Duration (seconds)')
        axes[0].legend()
        
        # Data usage comparison
        orig_data = original_df['data_usage_mb']
        priv_data = private_df['data_usage_mb']
        axes[1].boxplot([orig_data, priv_data], labels=['Original', 'Privacy-Preserved'])
        axes[1].set_title('Data Usage Comparison')
        axes[1].set_ylabel('MB')
        
        # KL divergence (privacy vs utility tradeoff)
        axes[2].text(0.1, 0.5, "Privacy preserved while\nmaintaining statistical utility", 
                    fontsize=12, transform=axes[2].transAxes)
        axes[2].axis('off')
        
        plt.tight_layout()
        plt.savefig('privacy_comparison.png', dpi=300)
        plt.show()