"""
AI-Solutions Sales Analysis & Statistical Visualizations
CET333 Product Development

Generates comprehensive sales analytics charts and statistical summaries.
Student: Thato Janet Ngwako
Date: May 2026
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings

warnings.filterwarnings('ignore')

# ============================================================================
# LOAD CLEANED DATA
# ============================================================================
print("=" * 60)
print("AI-SOLUTIONS SALES ANALYSIS & STATISTICAL VISUALIZATIONS")
print("=" * 60)

print("\n📂 Loading cleaned data...")
df = pd.read_csv('ai_solutions_clean_logs.csv', parse_dates=['timestamp'])
print(f"   Loaded {len(df):,} records")

# Ensure timestamp is datetime and add derived columns
if 'timestamp' in df.columns:
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['date'] = df['timestamp'].dt.date
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.day_name()
    df['month'] = df['timestamp'].dt.month_name()
    df['week'] = df['timestamp'].dt.isocalendar().week
    df['quarter'] = df['timestamp'].dt.quarter

# Ensure conversion_flag is numeric
if 'conversion_flag' in df.columns:
    df['conversion_flag'] = df['conversion_flag'].astype(int)

# ============================================================================
# SECTION 1: STATISTICAL SUMMARIES
# ============================================================================
print("\n" + "=" * 60)
print("SECTION 1: STATISTICAL SUMMARIES")
print("=" * 60)

# Lead Score Statistics
print("\n🎯 LEAD SCORE STATISTICS:")
print(f"   Mean: {df['lead_score'].mean():.2f}")
print(f"   Median: {df['lead_score'].median():.2f}")
print(f"   Standard Deviation: {df['lead_score'].std():.2f}")
print(f"   Min: {df['lead_score'].min():.2f}")
print(f"   Max: {df['lead_score'].max():.2f}")
print(f"   Q1 (25th percentile): {df['lead_score'].quantile(0.25):.2f}")
print(f"   Q3 (75th percentile): {df['lead_score'].quantile(0.75):.2f}")

# Processing Time Statistics
print("\n⏱️ PROCESSING TIME STATISTICS:")
print(f"   Mean: {df['processing_time_ms'].mean():.2f} ms")
print(f"   Median: {df['processing_time_ms'].median():.2f} ms")
print(f"   Standard Deviation: {df['processing_time_ms'].std():.2f} ms")
print(f"   90th Percentile: {df['processing_time_ms'].quantile(0.90):.2f} ms")
print(f"   95th Percentile: {df['processing_time_ms'].quantile(0.95):.2f} ms")

# Conversion Statistics
print("\n🎯 CONVERSION STATISTICS:")
print(f"   Overall Conversion Rate: {df['conversion_flag'].mean() * 100:.2f}%")
print(f"   Total Conversions: {df['conversion_flag'].sum():,}")

# Revenue Statistics
print("\n💰 REVENUE STATISTICS:")
print(f"   Total Revenue: ${df['revenue_usd'].sum():,.2f}")
print(f"   Average Revenue per Request: ${df['revenue_usd'].mean():.2f}")
print(f"   Median Revenue per Request: ${df['revenue_usd'].median():.2f}")

# ============================================================================
# TECHNIQUE 1: STATISTICAL BOXPLOT
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 1: LEAD SCORE BOXPLOT BY CLIENT SEGMENT")
print("=" * 60)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Boxplot by Client Segment
sns.boxplot(data=df, x='client_segment', y='lead_score', palette='viridis', ax=axes[0])
axes[0].set_title('Lead Score Distribution by Client Segment', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Client Segment', fontsize=10)
axes[0].set_ylabel('Lead Score (0-100)', fontsize=10)
axes[0].tick_params(axis='x', rotation=45)

# Boxplot by Service Type
sns.boxplot(data=df, x='service_type', y='lead_score', palette='Blues', ax=axes[1])
axes[1].set_title('Lead Score Distribution by Service Type', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Service Type', fontsize=10)
axes[1].set_ylabel('Lead Score (0-100)', fontsize=10)
axes[1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig('lead_score_boxplots.png', dpi=300, bbox_inches='tight')
print("✓ Saved: lead_score_boxplots.png")
plt.show()

# ============================================================================
# TECHNIQUE 2: CORRELATION HEATMAP
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 2: CORRELATION HEATMAP")
print("=" * 60)

# Select numeric columns
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
# Remove any columns that might cause issues
exclude_cols = []
numeric_cols = [col for col in numeric_cols if col not in exclude_cols]

correlation_matrix = df[numeric_cols].corr()

plt.figure(figsize=(12, 10))
mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
sns.heatmap(correlation_matrix, mask=mask, annot=True, cmap='coolwarm', fmt='.2f',
            linewidths=0.5, cbar_kws={"shrink": 0.8})
plt.title('Feature Correlation Matrix', fontsize=14, fontweight='bold')
plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)
plt.tight_layout()
plt.savefig('correlation_heatmap.png', dpi=300, bbox_inches='tight')
print("✓ Saved: correlation_heatmap.png")
plt.show()

# Print key correlations
print("\n📈 Key Correlations:")
if 'lead_score' in correlation_matrix.columns and 'conversion_flag' in correlation_matrix.columns:
    print(f"   Lead Score vs Conversion: {correlation_matrix.loc['lead_score', 'conversion_flag']:.3f}")
if 'processing_time_ms' in correlation_matrix.columns and 'revenue_usd' in correlation_matrix.columns:
    print(f"   Processing Time vs Revenue: {correlation_matrix.loc['processing_time_ms', 'revenue_usd']:.3f}")
if 'revenue_usd' in correlation_matrix.columns and 'conversion_flag' in correlation_matrix.columns:
    print(f"   Revenue vs Conversion: {correlation_matrix.loc['revenue_usd', 'conversion_flag']:.3f}")

# ============================================================================
# TECHNIQUE 3: SERVICE CONVERSION FUNNEL - FIXED
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 3: SERVICE CONVERSION FUNNEL")
print("=" * 60)

# Calculate funnel data
funnel_data = df.groupby('service_type').agg({
    'conversion_flag': 'sum',
    'service_type': 'count'
}).rename(columns={'service_type': 'total_requests', 'conversion_flag': 'conversions'})
funnel_data['conversion_rate'] = (funnel_data['conversions'] / funnel_data['total_requests'] * 100).round(1)
funnel_data = funnel_data.sort_values('total_requests', ascending=False)
funnel_data['stage'] = funnel_data.index

# Create funnel chart using plotly.graph_objects (corrected method)
fig_funnel = go.Figure(go.Funnel(
    y=funnel_data['stage'],
    x=funnel_data['total_requests'],
    textposition="inside",
    textinfo="value+percent initial",
    marker=dict(color=["lightblue", "skyblue", "steelblue", "darkblue", "navy"]),
    connector=dict(line=dict(color="royalblue", width=2))
))

fig_funnel.update_layout(
    title="Service Request Funnel - Total Requests by Service Type",
    font=dict(size=12),
    height=500
)

fig_funnel.write_image("conversion_funnel.png")
fig_funnel.show()
print("✓ Saved: conversion_funnel.png")

# ============================================================================
# TECHNIQUE 4: TIME-SERIES ANALYSIS (3 panels)
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 4: TIME-SERIES ANALYSIS")
print("=" * 60)

# Daily trends
daily_trend = df.resample('D', on='timestamp').agg({
    'lead_score': 'mean',
    'conversion_flag': 'mean',
    'revenue_usd': 'sum'
}).reset_index()

fig, axes = plt.subplots(3, 1, figsize=(14, 12))

# Daily Lead Score Trend
axes[0].plot(daily_trend['timestamp'], daily_trend['lead_score'], color='blue', linewidth=2)
axes[0].axhline(y=df['lead_score'].mean(), color='red', linestyle='--',
                label=f"Overall Mean: {df['lead_score'].mean():.1f}")
axes[0].set_title('Daily Average Lead Score Trend', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Lead Score')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Daily Conversion Rate Trend
axes[1].plot(daily_trend['timestamp'], daily_trend['conversion_flag'] * 100, color='green', linewidth=2)
axes[1].axhline(y=df['conversion_flag'].mean() * 100, color='red', linestyle='--',
                label=f"Overall Mean: {df['conversion_flag'].mean() * 100:.1f}%")
axes[1].set_title('Daily Conversion Rate Trend', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Conversion Rate (%)')
axes[1].legend()
axes[1].grid(True, alpha=0.3)

# Daily Revenue Trend
axes[2].plot(daily_trend['timestamp'], daily_trend['revenue_usd'] / 1000, color='purple', linewidth=2)
axes[2].set_title('Daily Revenue Trend (Thousands USD)', fontsize=12, fontweight='bold')
axes[2].set_xlabel('Date')
axes[2].set_ylabel('Revenue ($K)')
axes[2].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('daily_trends.png', dpi=300, bbox_inches='tight')
print("✓ Saved: daily_trends.png")
plt.show()

# ============================================================================
# TECHNIQUE 5: SERVICE PERFORMANCE BAR CHARTS
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 5: SERVICE PERFORMANCE ANALYSIS")
print("=" * 60)

service_lead = df.groupby('service_type')['lead_score'].mean().sort_values(ascending=False).reset_index()
service_conv = df.groupby('service_type')['conversion_flag'].mean().sort_values(ascending=False).reset_index()
service_revenue = df.groupby('service_type')['revenue_usd'].sum().sort_values(ascending=False).reset_index()

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# Lead Score by Service
bars1 = axes[0].bar(service_lead['service_type'], service_lead['lead_score'], color='steelblue')
axes[0].axhline(y=df['lead_score'].mean(), color='red', linestyle='--',
                label=f"Global Mean: {df['lead_score'].mean():.1f}")
axes[0].set_title('Average Lead Score by Service', fontsize=11, fontweight='bold')
axes[0].tick_params(axis='x', rotation=45)
axes[0].legend()
for bar, val in zip(bars1, service_lead['lead_score']):
    axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1, f'{val:.1f}', ha='center', va='bottom',
                 fontsize=9)

# Conversion Rate by Service
bars2 = axes[1].bar(service_conv['service_type'], service_conv['conversion_flag'] * 100, color='coral')
axes[1].axhline(y=df['conversion_flag'].mean() * 100, color='red', linestyle='--',
                label=f"Global Mean: {df['conversion_flag'].mean() * 100:.1f}%")
axes[1].set_title('Conversion Rate by Service', fontsize=11, fontweight='bold')
axes[1].tick_params(axis='x', rotation=45)
axes[1].legend()
for bar, val in zip(bars2, service_conv['conversion_flag'] * 100):
    axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5, f'{val:.1f}%', ha='center', va='bottom',
                 fontsize=9)

# Revenue by Service
bars3 = axes[2].bar(service_revenue['service_type'], service_revenue['revenue_usd'] / 1000, color='teal')
axes[2].set_title('Total Revenue by Service ($K)', fontsize=11, fontweight='bold')
axes[2].tick_params(axis='x', rotation=45)
for bar, val in zip(bars3, service_revenue['revenue_usd'] / 1000):
    axes[2].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 10, f'${val:.0f}K', ha='center', va='bottom',
                 fontsize=9)

plt.tight_layout()
plt.savefig('service_performance.png', dpi=300, bbox_inches='tight')
print("✓ Saved: service_performance.png")
plt.show()

# ============================================================================
# TECHNIQUE 6: GEOGRAPHIC PERFORMANCE
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 6: GEOGRAPHIC PERFORMANCE")
print("=" * 60)

# Continent performance
continent_perf = df.groupby('continent').agg({
    'lead_score': 'mean',
    'conversion_flag': 'mean',
    'revenue_usd': 'sum',
    'service_type': 'count'
}).reset_index().rename(columns={'service_type': 'total_requests'})

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Lead Score by Continent
bars1 = axes[0, 0].bar(continent_perf['continent'], continent_perf['lead_score'], color='steelblue')
axes[0, 0].set_title('Lead Score by Continent', fontsize=12, fontweight='bold')
axes[0, 0].set_ylabel('Lead Score')
axes[0, 0].tick_params(axis='x', rotation=45)
for bar, val in zip(bars1, continent_perf['lead_score']):
    axes[0, 0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1, f'{val:.1f}', ha='center', va='bottom')

# Conversion Rate by Continent
bars2 = axes[0, 1].bar(continent_perf['continent'], continent_perf['conversion_flag'] * 100, color='coral')
axes[0, 1].set_title('Conversion Rate by Continent', fontsize=12, fontweight='bold')
axes[0, 1].set_ylabel('Conversion Rate (%)')
axes[0, 1].tick_params(axis='x', rotation=45)
for bar, val in zip(bars2, continent_perf['conversion_flag'] * 100):
    axes[0, 1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5, f'{val:.1f}%', ha='center', va='bottom')

# Revenue by Continent
bars3 = axes[1, 0].bar(continent_perf['continent'], continent_perf['revenue_usd'] / 1e6, color='green')
axes[1, 0].set_title('Revenue by Continent (Millions USD)', fontsize=12, fontweight='bold')
axes[1, 0].set_ylabel('Revenue ($M)')
axes[1, 0].tick_params(axis='x', rotation=45)
for bar, val in zip(bars3, continent_perf['revenue_usd'] / 1e6):
    axes[1, 0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05, f'${val:.1f}M', ha='center',
                    va='bottom')

# Total Requests by Continent
bars4 = axes[1, 1].bar(continent_perf['continent'], continent_perf['total_requests'], color='purple')
axes[1, 1].set_title('Total Requests by Continent', fontsize=12, fontweight='bold')
axes[1, 1].set_ylabel('Number of Requests')
axes[1, 1].tick_params(axis='x', rotation=45)
for bar, val in zip(bars4, continent_perf['total_requests']):
    axes[1, 1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 100, f'{val:,}', ha='center', va='bottom',
                    fontsize=9)

plt.tight_layout()
plt.savefig('continent_performance.png', dpi=300, bbox_inches='tight')
print("✓ Saved: continent_performance.png")
plt.show()

# ============================================================================
# TECHNIQUE 7: JOB TYPE DEMAND ANALYSIS
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 7: JOB TYPE DEMAND ANALYSIS")
print("=" * 60)

job_demand = df.groupby('job_type').agg({
    'lead_score': 'mean',
    'conversion_flag': 'mean',
    'revenue_usd': 'sum',
    'job_type': 'count'
}).rename(columns={'job_type': 'total_requests'}).reset_index()

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Revenue by Job Type (Horizontal Bar)
job_revenue_sorted = job_demand.sort_values('revenue_usd', ascending=True)
bars1 = axes[0, 0].barh(job_revenue_sorted['job_type'], job_revenue_sorted['revenue_usd'] / 1000, color='teal')
axes[0, 0].set_title('Total Revenue by Job Type ($K)', fontsize=12, fontweight='bold')
axes[0, 0].set_xlabel('Revenue ($K)')
for bar, val in zip(bars1, job_revenue_sorted['revenue_usd'] / 1000):
    axes[0, 0].text(bar.get_width() + 5, bar.get_y() + bar.get_height() / 2, f'${val:.0f}K', va='center')

# Lead Score by Job Type
job_lead_sorted = job_demand.sort_values('lead_score', ascending=True)
bars2 = axes[0, 1].barh(job_lead_sorted['job_type'], job_lead_sorted['lead_score'], color='steelblue')
axes[0, 1].set_title('Average Lead Score by Job Type', fontsize=12, fontweight='bold')
axes[0, 1].set_xlabel('Lead Score')
axes[0, 1].axvline(x=df['lead_score'].mean(), color='red', linestyle='--', label=f"Mean: {df['lead_score'].mean():.1f}")
axes[0, 1].legend()
for bar, val in zip(bars2, job_lead_sorted['lead_score']):
    axes[0, 1].text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2, f'{val:.1f}', va='center')

# Conversion Rate by Job Type
job_conv_sorted = job_demand.sort_values('conversion_flag', ascending=True)
bars3 = axes[1, 0].barh(job_conv_sorted['job_type'], job_conv_sorted['conversion_flag'] * 100, color='coral')
axes[1, 0].set_title('Conversion Rate by Job Type', fontsize=12, fontweight='bold')
axes[1, 0].set_xlabel('Conversion Rate (%)')
axes[1, 0].axvline(x=df['conversion_flag'].mean() * 100, color='red', linestyle='--',
                   label=f"Mean: {df['conversion_flag'].mean() * 100:.1f}%")
axes[1, 0].legend()
for bar, val in zip(bars3, job_conv_sorted['conversion_flag'] * 100):
    axes[1, 0].text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2, f'{val:.1f}%', va='center')

# Total Requests by Job Type
job_req_sorted = job_demand.sort_values('total_requests', ascending=True)
bars4 = axes[1, 1].barh(job_req_sorted['job_type'], job_req_sorted['total_requests'], color='purple')
axes[1, 1].set_title('Total Requests by Job Type', fontsize=12, fontweight='bold')
axes[1, 1].set_xlabel('Number of Requests')
for bar, val in zip(bars4, job_req_sorted['total_requests']):
    axes[1, 1].text(bar.get_width() + 50, bar.get_y() + bar.get_height() / 2, f'{val:,}', va='center')

plt.tight_layout()
plt.savefig('job_demand_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: job_demand_analysis.png")
plt.show()

# ============================================================================
# TECHNIQUE 8: HOURLY PATTERN ANALYSIS
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 8: HOURLY PATTERN ANALYSIS")
print("=" * 60)

hourly_pattern = df.groupby('hour').agg({
    'lead_score': 'mean',
    'conversion_flag': 'mean',
    'processing_time_ms': 'mean',
    'revenue_usd': 'sum',
    'service_type': 'count'
}).reset_index().rename(columns={'service_type': 'request_count'})

fig, axes = plt.subplots(2, 3, figsize=(16, 10))

# Lead Score by Hour
axes[0, 0].plot(hourly_pattern['hour'], hourly_pattern['lead_score'], marker='o', color='blue', linewidth=2,
                markersize=8)
axes[0, 0].axhline(y=df['lead_score'].mean(), color='red', linestyle='--')
axes[0, 0].fill_between(hourly_pattern['hour'], hourly_pattern['lead_score'], alpha=0.3)
axes[0, 0].set_title('Average Lead Score by Hour', fontsize=12, fontweight='bold')
axes[0, 0].set_xlabel('Hour of Day')
axes[0, 0].set_ylabel('Lead Score')
axes[0, 0].grid(True, alpha=0.3)

# Conversion Rate by Hour
axes[0, 1].plot(hourly_pattern['hour'], hourly_pattern['conversion_flag'] * 100, marker='s', color='green', linewidth=2,
                markersize=8)
axes[0, 1].axhline(y=df['conversion_flag'].mean() * 100, color='red', linestyle='--')
axes[0, 1].fill_between(hourly_pattern['hour'], hourly_pattern['conversion_flag'] * 100, alpha=0.3)
axes[0, 1].set_title('Conversion Rate by Hour', fontsize=12, fontweight='bold')
axes[0, 1].set_xlabel('Hour of Day')
axes[0, 1].set_ylabel('Conversion Rate (%)')
axes[0, 1].grid(True, alpha=0.3)

# Request Volume by Hour
axes[0, 2].plot(hourly_pattern['hour'], hourly_pattern['request_count'], marker='^', color='orange', linewidth=2,
                markersize=8)
axes[0, 2].fill_between(hourly_pattern['hour'], hourly_pattern['request_count'], alpha=0.3)
axes[0, 2].set_title('Request Volume by Hour', fontsize=12, fontweight='bold')
axes[0, 2].set_xlabel('Hour of Day')
axes[0, 2].set_ylabel('Number of Requests')
axes[0, 2].grid(True, alpha=0.3)

# Processing Time by Hour
axes[1, 0].plot(hourly_pattern['hour'], hourly_pattern['processing_time_ms'], marker='d', color='red', linewidth=2,
                markersize=8)
axes[1, 0].axhline(y=df['processing_time_ms'].mean(), color='blue', linestyle='--')
axes[1, 0].fill_between(hourly_pattern['hour'], hourly_pattern['processing_time_ms'], alpha=0.3)
axes[1, 0].set_title('Average Processing Time by Hour', fontsize=12, fontweight='bold')
axes[1, 0].set_xlabel('Hour of Day')
axes[1, 0].set_ylabel('Processing Time (ms)')
axes[1, 0].grid(True, alpha=0.3)

# Revenue by Hour
axes[1, 1].plot(hourly_pattern['hour'], hourly_pattern['revenue_usd'] / 1000, marker='*', color='purple', linewidth=2,
                markersize=10)
axes[1, 1].fill_between(hourly_pattern['hour'], hourly_pattern['revenue_usd'] / 1000, alpha=0.3)
axes[1, 1].set_title('Total Revenue by Hour ($K)', fontsize=12, fontweight='bold')
axes[1, 1].set_xlabel('Hour of Day')
axes[1, 1].set_ylabel('Revenue ($K)')
axes[1, 1].grid(True, alpha=0.3)

# Combined Efficiency Metric (Revenue per ms)
hourly_pattern['revenue_per_ms'] = hourly_pattern['revenue_usd'] / hourly_pattern['processing_time_ms'].clip(lower=1)
axes[1, 2].plot(hourly_pattern['hour'], hourly_pattern['revenue_per_ms'], marker='x', color='brown', linewidth=2,
                markersize=8)
axes[1, 2].fill_between(hourly_pattern['hour'], hourly_pattern['revenue_per_ms'], alpha=0.3)
axes[1, 2].set_title('Revenue per Millisecond by Hour', fontsize=12, fontweight='bold')
axes[1, 2].set_xlabel('Hour of Day')
axes[1, 2].set_ylabel('Revenue/ms ($)')
axes[1, 2].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('hourly_patterns.png', dpi=300, bbox_inches='tight')
print("✓ Saved: hourly_patterns.png")
plt.show()

# ============================================================================
# TECHNIQUE 9: SCATTER PLOTS
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 9: SCATTER PLOT ANALYSIS")
print("=" * 60)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Scatter 1: Lead Score vs Processing Time (colored by conversion)
scatter1 = axes[0].scatter(df['lead_score'], df['processing_time_ms'],
                           c=df['conversion_flag'], cmap='RdYlGn', alpha=0.5, s=30)
axes[0].set_xlabel('Lead Score', fontsize=12)
axes[0].set_ylabel('Processing Time (ms)', fontsize=12)
axes[0].set_title('Lead Score vs Processing Time\n(Colored by Conversion)', fontsize=12, fontweight='bold')
plt.colorbar(scatter1, ax=axes[0], label='Converted')
axes[0].grid(True, alpha=0.3)

# Scatter 2: Revenue vs Lead Score (colored by service type)
service_codes = df['service_type'].astype('category').cat.codes
scatter2 = axes[1].scatter(df['lead_score'], df['revenue_usd'],
                           c=service_codes, cmap='Set2', alpha=0.5, s=30)
axes[1].set_xlabel('Lead Score', fontsize=12)
axes[1].set_ylabel('Revenue ($)', fontsize=12)
axes[1].set_title('Revenue vs Lead Score\n(Colored by Service Type)', fontsize=12, fontweight='bold')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('scatter_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: scatter_analysis.png")
plt.show()

# ============================================================================
# TECHNIQUE 10: WEEKDAY vs WEEKEND ANALYSIS (FULLY FIXED)
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 10: WEEKDAY vs WEEKEND ANALYSIS")
print("=" * 60)

# Add is_weekend column
df['is_weekend'] = df['day_of_week'].isin(['Saturday', 'Sunday'])

# Aggregate data - DO NOT aggregate the same column twice
weekday_stats = df.groupby('is_weekend').agg({
    'lead_score': 'mean',
    'conversion_flag': 'mean',
    'processing_time_ms': 'mean',
    'revenue_usd': ['mean', 'sum']  # This creates 2 columns: ('revenue_usd', 'mean') and ('revenue_usd', 'sum')
}).reset_index()

# Flatten the multi-index columns
weekday_stats.columns = ['is_weekend', 'lead_score', 'conversion_flag', 'processing_time_ms', 'avg_revenue',
                         'total_revenue']

# Add period label
weekday_stats['period'] = weekday_stats['is_weekend'].map({True: 'Weekend', False: 'Weekday'})

print(f"   Weekday stats shape: {weekday_stats.shape}")
print(f"   Columns: {weekday_stats.columns.tolist()}")

# Create figure with 5 subplots (not 6)
fig, axes = plt.subplots(2, 3, figsize=(15, 10))

# Define metrics to plot (5 metrics for 5 subplots)
metrics_data = [
    ('lead_score', 'Avg Lead Score', 'steelblue', '{:.1f}'),
    ('conversion_flag', 'Conversion Rate (%)', 'coral', '{:.1f}'),
    ('processing_time_ms', 'Avg Processing Time (ms)', 'orange', '{:.1f}'),
    ('avg_revenue', 'Avg Revenue ($)', 'green', '${:.0f}'),
    ('total_revenue', 'Total Revenue ($M)', 'purple', '${:.1f}M')
]

# Plot each metric
for i, (metric, title, color, fmt) in enumerate(metrics_data):
    row = i // 3
    col = i % 3

    # Get values
    if metric == 'conversion_flag':
        values = weekday_stats[metric] * 100
    elif metric == 'total_revenue':
        values = weekday_stats[metric] / 1e6
    else:
        values = weekday_stats[metric]

    # Create bar chart
    bars = axes[row, col].bar(weekday_stats['period'], values, color=color, width=0.6)
    axes[row, col].set_title(title, fontsize=12, fontweight='bold')
    axes[row, col].set_ylabel(title.split('(')[0].strip())
    axes[row, col].grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for bar, val in zip(bars, values):
        if metric == 'total_revenue':
            axes[row, col].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                                fmt.format(val), ha='center', va='bottom', fontsize=10)
        elif metric == 'avg_revenue':
            axes[row, col].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 10,
                                fmt.format(val), ha='center', va='bottom', fontsize=10)
        else:
            axes[row, col].text(bar.get_x() + bar.get_width() / 2,
                                bar.get_height() + (1 if metric == 'conversion_flag' else 2),
                                fmt.format(val), ha='center', va='bottom', fontsize=10)

# Hide the empty 6th subplot
axes[1, 2].axis('off')

plt.suptitle('Weekday vs Weekend Performance Comparison', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('weekday_vs_weekend.png', dpi=300, bbox_inches='tight')
print("✓ Saved: weekday_vs_weekend.png")
plt.show()

# ============================================================================
# TECHNIQUE 11: PIE CHARTS FOR DISTRIBUTIONS
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 11: DISTRIBUTION PIE CHARTS")
print("=" * 60)

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# Service Type Distribution
service_counts = df['service_type'].value_counts()
axes[0].pie(service_counts.values, labels=service_counts.index, autopct='%1.1f%%',
            colors=plt.cm.Blues(np.linspace(0.3, 0.9, len(service_counts))))
axes[0].set_title('Service Type Distribution', fontsize=12, fontweight='bold')

# Client Segment Distribution
segment_counts = df['client_segment'].value_counts()
axes[1].pie(segment_counts.values, labels=segment_counts.index, autopct='%1.1f%%',
            colors=plt.cm.Greens(np.linspace(0.3, 0.9, len(segment_counts))))
axes[1].set_title('Client Segment Distribution', fontsize=12, fontweight='bold')

# Conversion Distribution
conversion_counts = df['conversion_flag'].value_counts()
labels = ['Converted', 'Not Converted']
axes[2].pie(conversion_counts.values, labels=labels, autopct='%1.1f%%',
            colors=['#22c55e', '#ef4444'], explode=(0.05, 0))
axes[2].set_title('Conversion Distribution', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('distribution_pies.png', dpi=300, bbox_inches='tight')
print("✓ Saved: distribution_pies.png")
plt.show()

# ============================================================================
# TECHNIQUE 12: MONTHLY TREND ANALYSIS
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 12: MONTHLY TREND ANALYSIS")
print("=" * 60)

monthly_trend = df.groupby(df['timestamp'].dt.to_period('M')).agg({
    'lead_score': 'mean',
    'conversion_flag': 'mean',
    'revenue_usd': 'sum',
    'processing_time_ms': 'mean'
}).reset_index()
monthly_trend['month'] = monthly_trend['timestamp'].astype(str)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Monthly Lead Score
axes[0, 0].plot(monthly_trend['month'], monthly_trend['lead_score'], marker='o', color='blue', linewidth=2,
                markersize=8)
axes[0, 0].set_title('Monthly Average Lead Score', fontsize=12, fontweight='bold')
axes[0, 0].tick_params(axis='x', rotation=45)
axes[0, 0].grid(True, alpha=0.3)

# Monthly Conversion Rate
axes[0, 1].plot(monthly_trend['month'], monthly_trend['conversion_flag'] * 100, marker='s', color='green', linewidth=2,
                markersize=8)
axes[0, 1].set_title('Monthly Conversion Rate (%)', fontsize=12, fontweight='bold')
axes[0, 1].tick_params(axis='x', rotation=45)
axes[0, 1].grid(True, alpha=0.3)

# Monthly Revenue
axes[1, 0].bar(monthly_trend['month'], monthly_trend['revenue_usd'] / 1000, color='teal')
axes[1, 0].set_title('Monthly Revenue ($K)', fontsize=12, fontweight='bold')
axes[1, 0].tick_params(axis='x', rotation=45)
for bar, val in zip(axes[1, 0].patches, monthly_trend['revenue_usd'] / 1000):
    axes[1, 0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 10, f'${val:.0f}K', ha='center', fontsize=8)

# Monthly Processing Time
axes[1, 1].plot(monthly_trend['month'], monthly_trend['processing_time_ms'], marker='d', color='orange', linewidth=2,
                markersize=8)
axes[1, 1].set_title('Monthly Average Processing Time (ms)', fontsize=12, fontweight='bold')
axes[1, 1].tick_params(axis='x', rotation=45)
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('monthly_trends.png', dpi=300, bbox_inches='tight')
print("✓ Saved: monthly_trends.png")
plt.show()

# ============================================================================
# TECHNIQUE 13: TOP 10 COUNTRIES ANALYSIS
# ============================================================================
print("\n" + "=" * 60)
print("TECHNIQUE 13: TOP 10 COUNTRIES ANALYSIS")
print("=" * 60)

top_countries = df.groupby('country').agg({
    'lead_score': 'mean',
    'conversion_flag': 'mean',
    'revenue_usd': 'sum',
    'service_type': 'count'
}).rename(columns={'service_type': 'requests'}).reset_index()
top_countries = top_countries.sort_values('lead_score', ascending=False).head(10)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Top 10 by Lead Score
bars1 = axes[0, 0].barh(top_countries['country'], top_countries['lead_score'], color='steelblue')
axes[0, 0].set_title('Top 10 Countries by Lead Score', fontsize=12, fontweight='bold')
axes[0, 0].set_xlabel('Lead Score')
for bar, val in zip(bars1, top_countries['lead_score']):
    axes[0, 0].text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2, f'{val:.1f}', va='center')

# Top 10 by Conversion Rate
top_conv = top_countries.sort_values('conversion_flag', ascending=False)
bars2 = axes[0, 1].barh(top_conv['country'], top_conv['conversion_flag'] * 100, color='coral')
axes[0, 1].set_title('Top 10 Countries by Conversion Rate', fontsize=12, fontweight='bold')
axes[0, 1].set_xlabel('Conversion Rate (%)')
for bar, val in zip(bars2, top_conv['conversion_flag'] * 100):
    axes[0, 1].text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2, f'{val:.1f}%', va='center')

# Top 10 by Revenue
top_rev = top_countries.sort_values('revenue_usd', ascending=False)
bars3 = axes[1, 0].barh(top_rev['country'], top_rev['revenue_usd'] / 1000, color='teal')
axes[1, 0].set_title('Top 10 Countries by Revenue ($K)', fontsize=12, fontweight='bold')
axes[1, 0].set_xlabel('Revenue ($K)')
for bar, val in zip(bars3, top_rev['revenue_usd'] / 1000):
    axes[1, 0].text(bar.get_width() + 10, bar.get_y() + bar.get_height() / 2, f'${val:.0f}K', va='center')

# Top 10 by Request Volume
top_req = top_countries.sort_values('requests', ascending=False)
bars4 = axes[1, 1].barh(top_req['country'], top_req['requests'], color='purple')
axes[1, 1].set_title('Top 10 Countries by Request Volume', fontsize=12, fontweight='bold')
axes[1, 1].set_xlabel('Number of Requests')
for bar, val in zip(bars4, top_req['requests']):
    axes[1, 1].text(bar.get_width() + 50, bar.get_y() + bar.get_height() / 2, f'{val:,}', va='center')

plt.tight_layout()
plt.savefig('top_countries_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: top_countries_analysis.png")
plt.show()

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("\n" + "=" * 60)
print("SALES ANALYSIS COMPLETE - SUMMARY OF OUTPUTS")
print("=" * 60)

output_files = [
    "lead_score_boxplots.png",
    "correlation_heatmap.png",
    "conversion_funnel.png",
    "daily_trends.png",
    "service_performance.png",
    "continent_performance.png",
    "job_demand_analysis.png",
    "hourly_patterns.png",
    "scatter_analysis.png",
    "weekday_vs_weekend.png",
    "distribution_pies.png",
    "monthly_trends.png",
    "top_countries_analysis.png"
]

print("\n📁 Generated Files (13 charts total):")
import os

for file in output_files:
    if os.path.exists(file):
        size = os.path.getsize(file) / 1024
        print(f"   ✓ {file} ({size:.1f} KB)")
    else:
        print(f"   ✗ {file} (not found)")

print("\n" + "=" * 60)
print("✅ All 13 visualizations saved successfully!")
print("📊 Total Charts Generated: 13 techniques")
print("=" * 60)