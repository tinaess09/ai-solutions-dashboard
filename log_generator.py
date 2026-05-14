"""
AI-Solutions Synthetic IIS Web Server Log Generator
CET333 Product Development

Generates realistic web server log data for sales analytics dashboard.
Supports 50,000 to 1,000,000 records.

Student: Thato Janet Ngwako
Date: May 2026
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

# ============================================================================
# CONFIGURATION
# ============================================================================
print("=" * 60)
print("AI-SOLUTIONS IIS WEB SERVER LOG GENERATOR")
print("=" * 60)

# Configuration - Change these as needed
NUM_RECORDS = 50000  # Can be set to 50000, 100000, 500000, or 1000000
OUTPUT_FILE = "ai_solutions_raw_logs.csv"
RANDOM_SEED = 42

# Set random seeds for reproducibility
np.random.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

print(f"\n📊 Generating {NUM_RECORDS:,} synthetic log records...")

# ============================================================================
# COUNTRY AND CONTINENT MAPPING
# ============================================================================
country_continent = {
    # North America (15% of traffic)
    'USA': 'North America',
    'Canada': 'North America',
    'Mexico': 'North America',

    # Europe (25% of traffic)
    'UK': 'Europe',
    'Germany': 'Europe',
    'France': 'Europe',
    'Spain': 'Europe',
    'Italy': 'Europe',

    # Asia (25% of traffic)
    'China': 'Asia',
    'India': 'Asia',
    'Japan': 'Asia',
    'South Korea': 'Asia',
    'Singapore': 'Asia',

    # South America (10% of traffic)
    'Brazil': 'South America',
    'Argentina': 'South America',
    'Chile': 'South America',

    # Africa (15% of traffic - FOCUS on Southern Africa)
    'South Africa': 'Africa',
    'Nigeria': 'Africa',
    'Kenya': 'Africa',
    'Egypt': 'Africa',

    # Oceania (10% of traffic)
    'Australia': 'Oceania',
    'New Zealand': 'Oceania'
}

countries = list(country_continent.keys())
continents = list(set(country_continent.values()))

# Weighted probabilities for realistic distribution
country_probabilities = {
    # North America
    'USA': 0.10, 'Canada': 0.03, 'Mexico': 0.02,
    # Europe
    'UK': 0.08, 'Germany': 0.06, 'France': 0.05, 'Spain': 0.03, 'Italy': 0.03,
    # Asia
    'China': 0.08, 'India': 0.07, 'Japan': 0.05, 'South Korea': 0.03, 'Singapore': 0.02,
    # South America
    'Brazil': 0.05, 'Argentina': 0.03, 'Chile': 0.02,
    # Africa - Weighted higher for Southern Africa focus
    'South Africa': 0.08, 'Nigeria': 0.04, 'Kenya': 0.02, 'Egypt': 0.01,
    # Oceania
    'Australia': 0.06, 'New Zealand': 0.04
}

# Ensure probabilities sum to 1
total_prob = sum(country_probabilities.values())
for country in country_probabilities:
    country_probabilities[country] /= total_prob

# ============================================================================
# SERVICE TYPES AND ENDPOINTS
# ============================================================================
service_types = {
    'AI Assistant': {
        'endpoints': ['/api/assistant', '/assistant/query', '/va/request'],
        'weight': 0.35,
        'conversion_rate': 0.25
    },
    'Demo Request': {
        'endpoints': ['/demo/schedule', '/request-demo', '/scheduledemo.php'],
        'weight': 0.25,
        'conversion_rate': 0.35
    },
    'Prototype': {
        'endpoints': ['/prototype/view', '/prototype/download', '/prototype.php'],
        'weight': 0.20,
        'conversion_rate': 0.30
    },
    'Support': {
        'endpoints': ['/support/ticket', '/help/request', '/support.php'],
        'weight': 0.12,
        'conversion_rate': 0.15
    },
    'Training': {
        'endpoints': ['/training/enroll', '/course/signup', '/training.php'],
        'weight': 0.08,
        'conversion_rate': 0.20
    }
}

# ============================================================================
# JOB TYPES
# ============================================================================
job_types = ['Software Dev', 'Data Science', 'Cloud', 'Cybersecurity', 'Consulting']
job_probabilities = [0.35, 0.25, 0.20, 0.12, 0.08]

# ============================================================================
# EVENT TYPES
# ============================================================================
event_types = ['Webinar', 'Conference', 'Workshop', 'Demo Day', 'None']
event_probabilities = [0.15, 0.10, 0.10, 0.05, 0.60]

# ============================================================================
# CLIENT SEGMENTS
# ============================================================================
client_segments = ['SME', 'Enterprise', 'Startup', 'Government']
segment_probabilities = [0.40, 0.30, 0.20, 0.10]

# ============================================================================
# GENERATE TIMESTAMPS - FIXED VERSION
# ============================================================================
print("   Generating timestamps...")
start_date = datetime(2025, 1, 1, 0, 0, 0)
end_date = datetime(2026, 4, 30, 23, 59, 59)
total_seconds = int((end_date - start_date).total_seconds())

# FIX: Convert numpy int32 to Python int using .tolist() or int()
random_seconds = np.random.randint(0, total_seconds, NUM_RECORDS)
# Convert to regular Python ints to avoid numpy.int32 error
random_seconds_list = [int(sec) for sec in random_seconds]
timestamps = [start_date + timedelta(seconds=sec) for sec in random_seconds_list]
timestamps.sort()  # Sort for realistic time series

# ============================================================================
# GENERATE IP ADDRESSES
# ============================================================================
print("   Generating IP addresses...")


def generate_ip():
    return f"{np.random.randint(1, 255)}.{np.random.randint(0, 255)}.{np.random.randint(0, 255)}.{np.random.randint(1, 255)}"


ip_addresses = [generate_ip() for _ in range(NUM_RECORDS)]

# ============================================================================
# GENERATE HTTP STATUS CODES
# ============================================================================
print("   Generating HTTP status codes...")
status_codes = [200, 201, 304, 400, 401, 403, 404, 500]
status_weights = [0.85, 0.05, 0.03, 0.02, 0.01, 0.01, 0.02, 0.01]
http_status = np.random.choice(status_codes, NUM_RECORDS, p=status_weights)

# ============================================================================
# GENERATE MAIN DATAFRAME
# ============================================================================
print("   Generating main dataset...")

# Generate countries based on probabilities
countries_list = list(country_probabilities.keys())
countries_probs = list(country_probabilities.values())
generated_countries = np.random.choice(countries_list, NUM_RECORDS, p=countries_probs)

# Generate service types
service_list = list(service_types.keys())
service_weights = [service_types[s]['weight'] for s in service_list]
generated_services = np.random.choice(service_list, NUM_RECORDS, p=service_weights)

# Generate endpoints based on service type
endpoints = []
for service in generated_services:
    endpoints.append(np.random.choice(service_types[service]['endpoints']))

# Generate other fields
lead_scores = np.random.normal(65, 18, NUM_RECORDS).clip(0, 100)
processing_times = np.random.exponential(120, NUM_RECORDS).clip(10, 500)

# Generate conversion flags based on service type and lead score
conversion_flags = []
for i in range(NUM_RECORDS):
    service = generated_services[i]
    lead_score = lead_scores[i]
    base_rate = service_types[service]['conversion_rate']
    # Higher lead score increases conversion probability
    adjusted_rate = base_rate * (0.5 + (lead_score / 100))
    conversion_flags.append(1 if random.random() < adjusted_rate else 0)

# Generate remaining fields
client_segments_gen = np.random.choice(client_segments, NUM_RECORDS, p=segment_probabilities)
job_types_gen = np.random.choice(job_types, NUM_RECORDS, p=job_probabilities)
event_types_gen = np.random.choice(event_types, NUM_RECORDS, p=event_probabilities)
revenues = np.random.normal(500, 200, NUM_RECORDS).clip(50, 2000)

# ============================================================================
# CREATE DATAFRAME
# ============================================================================
print("   Creating DataFrame...")

df = pd.DataFrame({
    'timestamp': timestamps,
    'ip_address': ip_addresses,
    'http_method': np.random.choice(['GET', 'POST'], NUM_RECORDS, p=[0.7, 0.3]),
    'endpoint': endpoints,
    'http_status': http_status,
    'country': generated_countries,
    'service_type': generated_services,
    'lead_score': lead_scores,
    'processing_time_ms': processing_times,
    'conversion_flag': conversion_flags,
    'client_segment': client_segments_gen,
    'job_type': job_types_gen,
    'event_type': event_types_gen,
    'revenue_usd': revenues
})

# Add derived columns
df['continent'] = df['country'].map(country_continent)
df['hour'] = df['timestamp'].dt.hour
df['day_of_week'] = df['timestamp'].dt.day_name()
df['month'] = df['timestamp'].dt.month_name()

# ============================================================================
# SAVE TO CSV
# ============================================================================
print(f"\n💾 Saving to {OUTPUT_FILE}...")
df.to_csv(OUTPUT_FILE, index=False)

# ============================================================================
# STATISTICS SUMMARY
# ============================================================================
print("\n" + "=" * 60)
print("GENERATION COMPLETE - STATISTICS SUMMARY")
print("=" * 60)
print(f"\n📊 Total Records: {len(df):,}")
print(f"📅 Date Range: {df['timestamp'].min()} to {df['timestamp'].max()}")
print(f"\n🌍 Geographic Distribution:")
for continent in df['continent'].value_counts().index:
    count = df['continent'].value_counts()[continent]
    pct = count / len(df) * 100
    print(f"   {continent}: {count:,} ({pct:.1f}%)")

print(f"\n🎯 Service Type Distribution:")
for service in df['service_type'].value_counts().index:
    count = df['service_type'].value_counts()[service]
    pct = count / len(df) * 100
    print(f"   {service}: {count:,} ({pct:.1f}%)")

print(f"\n📈 Lead Score Statistics:")
print(f"   Mean: {df['lead_score'].mean():.2f}")
print(f"   Median: {df['lead_score'].median():.2f}")
print(f"   Std Dev: {df['lead_score'].std():.2f}")

print(f"\n🎯 Conversion Statistics:")
print(f"   Overall Conversion Rate: {df['conversion_flag'].mean() * 100:.1f}%")
print(f"   Total Conversions: {df['conversion_flag'].sum():,}")

print(f"\n💰 Revenue Statistics:")
print(f"   Total Revenue: ${df['revenue_usd'].sum():,.0f}")
print(f"   Average Revenue/Request: ${df['revenue_usd'].mean():.2f}")

# File size
file_size = os.path.getsize(OUTPUT_FILE) if os.path.exists(OUTPUT_FILE) else 0
print(f"\n📁 File size: {file_size / 1024 / 1024:.2f} MB")

print("\n" + "=" * 60)
print("✅ Generation complete! Ready for data cleaning.")
print("=" * 60)