"""
AI-Solutions Data Cleaning Pipeline
CET333 Product Development

Cleans and preprocesses raw IIS web server logs for analysis.

Student: Thato Janet Ngwako
Date: May 2026
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os

# ============================================================================
# CONFIGURATION
# ============================================================================
INPUT_FILE = "ai_solutions_raw_logs.csv"
OUTPUT_FILE = "ai_solutions_clean_logs.csv"

print("=" * 60)
print("AI-SOLUTIONS DATA CLEANING PIPELINE")
print("=" * 60)

# ============================================================================
# LOAD DATA
# ============================================================================
print(f"\n📂 Loading data from {INPUT_FILE}...")
df = pd.read_csv(INPUT_FILE, parse_dates=['timestamp'])
print(f"   Initial shape: {df.shape[0]} rows, {df.shape[1]} columns")
print(f"   Memory usage: {df.memory_usage().sum() / 1024**2:.2f} MB")

# ============================================================================
# 1. HANDLE MISSING VALUES
# ============================================================================
print("\n" + "-" * 40)
print("1. HANDLING MISSING VALUES")
print("-" * 40)

missing_before = df.isnull().sum().sum()
print(f"   Missing values before: {missing_before}")

# Handle missing categorical data
categorical_cols = ['country', 'service_type', 'client_segment', 'job_type', 'event_type', 'continent']
for col in categorical_cols:
    if col in df.columns:
        missing_count = df[col].isnull().sum()
        if missing_count > 0:
            df[col] = df[col].fillna('Unknown')
            print(f"   ✓ Filled {missing_count} missing values in '{col}'")

# Handle missing numerical data
numerical_cols = ['lead_score', 'processing_time_ms', 'revenue_usd']
for col in numerical_cols:
    if col in df.columns:
        missing_count = df[col].isnull().sum()
        if missing_count > 0:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            print(f"   ✓ Imputed {missing_count} missing values in '{col}' with median ({median_val:.2f})")

missing_after = df.isnull().sum().sum()
print(f"   Missing values after: {missing_after}")

# ============================================================================
# 2. REMOVE DUPLICATES
# ============================================================================
print("\n" + "-" * 40)
print("2. REMOVING DUPLICATES")
print("-" * 40)

duplicates_before = df.duplicated().sum()
print(f"   Duplicate rows before: {duplicates_before}")

if duplicates_before > 0:
    df = df.drop_duplicates()
    print(f"   ✓ Removed {duplicates_before} duplicate rows")

# ============================================================================
# 3. REMOVE IMPOSSIBLE OUTLIERS (DATA INTEGRITY)
# ============================================================================
print("\n" + "-" * 40)
print("3. REMOVING IMPOSSIBLE OUTLIERS")
print("-" * 40)

# Lead score must be between 0 and 100
invalid_lead_scores = df[df['lead_score'] < 0].shape[0] + df[df['lead_score'] > 100].shape[0]
if invalid_lead_scores > 0:
    df = df[(df['lead_score'] >= 0) & (df['lead_score'] <= 100)]
    print(f"   ✓ Removed {invalid_lead_scores} rows with invalid lead scores")

# Processing time must be positive
invalid_processing_time = df[df['processing_time_ms'] < 0].shape[0]
if invalid_processing_time > 0:
    df = df[df['processing_time_ms'] >= 0]
    print(f"   ✓ Removed {invalid_processing_time} rows with negative processing time")

# Revenue must be positive
invalid_revenue = df[df['revenue_usd'] < 0].shape[0]
if invalid_revenue > 0:
    df = df[df['revenue_usd'] >= 0]
    print(f"   ✓ Removed {invalid_revenue} rows with negative revenue")

# ============================================================================
# 4. STATISTICAL OUTLIER CAPPING (WINSORIZATION)
# ============================================================================
print("\n" + "-" * 40)
print("4. STATISTICAL OUTLIER CAPPING")
print("-" * 40)

# Cap processing time at 99th percentile
q_99 = df['processing_time_ms'].quantile(0.99)
before_cap = df[df['processing_time_ms'] > q_99].shape[0]
df['processing_time_ms'] = np.where(df['processing_time_ms'] > q_99, q_99, df['processing_time_ms'])
print(f"   ✓ Capped {before_cap} processing_time outliers at {q_99:.0f}ms (99th percentile)")

# Cap lead score at 95th percentile (high-end outliers)
q_95 = df['lead_score'].quantile(0.95)
lead_before_cap = df[df['lead_score'] > q_95].shape[0]
df['lead_score'] = np.where(df['lead_score'] > q_95, q_95, df['lead_score'])
print(f"   ✓ Capped {lead_before_cap} lead_score outliers at {q_95:.1f} (95th percentile)")

# ============================================================================
# 5. DATA TYPE STANDARDIZATION
# ============================================================================
print("\n" + "-" * 40)
print("5. DATA TYPE STANDARDIZATION")
print("-" * 40)

# Ensure timestamp is datetime
df['timestamp'] = pd.to_datetime(df['timestamp'])
print(f"   ✓ Timestamp type: {df['timestamp'].dtype}")

# Convert boolean columns
if 'conversion_flag' in df.columns:
    df['conversion_flag'] = df['conversion_flag'].astype(bool)
    print(f"   ✓ Conversion flag type: bool")

# Convert categorical columns to category type for memory efficiency
category_cols = ['country', 'continent', 'service_type', 'client_segment', 'job_type', 'event_type', 'day_of_week', 'month']
for col in category_cols:
    if col in df.columns:
        df[col] = df[col].astype('category')
print(f"   ✓ Converted categorical columns to category type")

# ============================================================================
# 6. FEATURE EXTRACTION
# ============================================================================
print("\n" + "-" * 40)
print("6. FEATURE EXTRACTION")
print("-" * 40)

# Extract temporal features
df['hour'] = df['timestamp'].dt.hour
df['day_of_week'] = df['timestamp'].dt.day_name()
df['month'] = df['timestamp'].dt.month_name()
df['week'] = df['timestamp'].dt.isocalendar().week
df['quarter'] = df['timestamp'].dt.quarter
df['is_weekend'] = df['day_of_week'].isin(['Saturday', 'Sunday']).astype(int)
print(f"   ✓ Added temporal features: hour, day_of_week, month, week, quarter, is_weekend")

# Extract geographic features from IP if needed (for demonstration)
df['ip_class'] = df['ip_address'].apply(lambda x: x.split('.')[0] if isinstance(x, str) else 'Unknown')
print(f"   ✓ Added IP class feature")

# Add derived business metrics
df['conversion_value_usd'] = df['conversion_flag'] * df['revenue_usd']
df['revenue_per_minute_ms'] = df['revenue_usd'] / df['processing_time_ms'].clip(lower=1)
print(f"   ✓ Added business metrics: conversion_value_usd, revenue_per_minute_ms")

# ============================================================================
# 7. STRING NORMALIZATION
# ============================================================================
print("\n" + "-" * 40)
print("7. STRING NORMALIZATION")
print("-" * 40)

# Standardize service type names
df['service_type'] = df['service_type'].str.strip().str.title()
print(f"   ✓ Normalized service_type values: {df['service_type'].unique().tolist()}")

# Standardize country names
df['country'] = df['country'].str.strip().str.title()
print(f"   ✓ Normalized country names")

# ============================================================================
# 8. CATEGORICAL ENCODING (for machine learning)
# ============================================================================
print("\n" + "-" * 40)
print("8. CATEGORICAL ENCODING")
print("-" * 40)

# Create encoded versions for ML
from sklearn.preprocessing import LabelEncoder

label_encoders = {}
for col in ['service_type', 'client_segment', 'job_type', 'continent']:
    if col in df.columns:
        le = LabelEncoder()
        df[f'{col}_encoded'] = le.fit_transform(df[col].astype(str))
        label_encoders[col] = le
        print(f"   ✓ Encoded '{col}' -> '{col}_encoded'")

# ============================================================================
# 9. MEMORY OPTIMIZATION
# ============================================================================
print("\n" + "-" * 40)
print("9. MEMORY OPTIMIZATION")
print("-" * 40)

memory_before = df.memory_usage().sum() / 1024**2

# Downcast numeric columns
numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
for col in numeric_cols:
    if col in df.columns:
        if df[col].dtype == 'int64':
            df[col] = pd.to_numeric(df[col], downcast='integer')
        elif df[col].dtype == 'float64':
            df[col] = pd.to_numeric(df[col], downcast='float')

memory_after = df.memory_usage().sum() / 1024**2
print(f"   Memory before: {memory_before:.2f} MB")
print(f"   Memory after: {memory_after:.2f} MB")
print(f"   Memory saved: {memory_before - memory_after:.2f} MB ({((memory_before - memory_after)/memory_before)*100:.1f}%)")

# ============================================================================
# 10. VALIDATION CHECKS
# ============================================================================
print("\n" + "-" * 40)
print("10. VALIDATION CHECKS")
print("-" * 40)

# Check for remaining nulls
remaining_nulls = df.isnull().sum().sum()
print(f"   Remaining null values: {remaining_nulls}")
assert remaining_nulls == 0, "Still have null values!"

# Check data ranges
print(f"   Lead score range: {df['lead_score'].min():.1f} - {df['lead_score'].max():.1f}")
print(f"   Processing time range: {df['processing_time_ms'].min():.0f} - {df['processing_time_ms'].max():.0f} ms")
print(f"   Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")

# Check continent mapping
valid_continents = df['continent'].isnull().sum() == 0
print(f"   Continent mapping: {'✓ Complete' if valid_continents else '⚠ Missing'}")

# ============================================================================
# SAVE CLEANED DATA
# ============================================================================
print(f"\n💾 Saving cleaned data to {OUTPUT_FILE}...")
df.to_csv(OUTPUT_FILE, index=False)

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("\n" + "=" * 60)
print("CLEANING PIPELINE COMPLETE - SUMMARY")
print("=" * 60)
print(f"\n📊 Final dataset shape: {df.shape[0]:,} rows, {df.shape[1]} columns")
print(f"📁 File size: {os.path.getsize(OUTPUT_FILE) / 1024 / 1024:.2f} MB")
print(f"📅 Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
print(f"\n✅ Ready for analysis and visualization!")
print("=" * 60)