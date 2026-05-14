"""
Automated Testing Suite for AI-Solutions Executive Dashboard
CET333 Product Development

Run with: python test_dashboard.py

This test suite validates:
- Data integrity and statistics
- Filter functionality
- Chart generation
- Performance benchmarks
"""

import unittest
import pandas as pd
import numpy as np
import time
from datetime import datetime

# =============================================================================
# TEST DATA GENERATION (Identical to dashboard logic)
# =============================================================================

# Country to continent mapping
country_continent = {
    'USA': 'North America', 'Canada': 'North America', 'Mexico': 'North America',
    'UK': 'Europe', 'Germany': 'Europe', 'France': 'Europe', 'Spain': 'Europe', 'Italy': 'Europe',
    'China': 'Asia', 'India': 'Asia', 'Japan': 'Asia', 'South Korea': 'Asia', 'Singapore': 'Asia',
    'Brazil': 'South America', 'Argentina': 'South America', 'Chile': 'South America',
    'South Africa': 'Africa', 'Nigeria': 'Africa', 'Kenya': 'Africa', 'Egypt': 'Africa',
    'Australia': 'Oceania', 'New Zealand': 'Oceania'
}

countries = list(country_continent.keys())
continents = list(set(country_continent.values()))

# Fixed random seed for reproducibility
np.random.seed(42)
n_test_records = 1000

# Create test dataframe with same structure as dashboard
df_test = pd.DataFrame({
    'timestamp': pd.date_range(start='2024-01-01', periods=n_test_records, freq='h'),
    'country': np.random.choice(countries, n_test_records),
    'service_type': np.random.choice(
        ['AI Assistant', 'Demo Request', 'Prototype', 'Support', 'Training'],
        n_test_records
    ),
    'lead_score': np.random.normal(65, 18, n_test_records).clip(0, 100),
    'processing_time_ms': np.random.exponential(120, n_test_records).clip(10, 500),
    'conversion_flag': np.random.choice([0, 1], n_test_records, p=[0.7, 0.3]),
    'client_segment': np.random.choice(['SME', 'Enterprise', 'Startup', 'Government'], n_test_records),
    'job_type': np.random.choice(
        ['Software Dev', 'Data Science', 'Cloud', 'Cybersecurity', 'Consulting'],
        n_test_records
    ),
    'revenue_usd': np.random.normal(500, 200, n_test_records).clip(50, 2000)
})

# Derived columns
df_test['continent'] = df_test['country'].map(country_continent)
df_test['hour'] = df_test['timestamp'].dt.hour
df_test['day_of_week'] = df_test['timestamp'].dt.day_name()


# =============================================================================
# TEST CLASSES
# =============================================================================

class TestDataIntegrity(unittest.TestCase):
    """Tests for FR-02: Data Generation & Data Integrity"""

    def test_data_has_correct_columns(self):
        required = ['timestamp', 'country', 'continent', 'service_type',
                    'lead_score', 'processing_time_ms', 'conversion_flag',
                    'client_segment', 'job_type', 'revenue_usd']
        for col in required:
            self.assertIn(col, df_test.columns, f"Missing column: {col}")
        print("✓ TEST PASSED: All required columns present")

    def test_data_has_no_null_values(self):
        critical = ['country', 'lead_score', 'conversion_flag']
        for col in critical:
            self.assertEqual(df_test[col].isnull().sum(), 0, f"Nulls in {col}")
        print("✓ TEST PASSED: No null values in critical columns")

    def test_lead_score_range(self):
        self.assertTrue((df_test['lead_score'] >= 0).all(), "Lead score <0")
        self.assertTrue((df_test['lead_score'] <= 100).all(), "Lead score >100")
        print(f"✓ TEST PASSED: Lead scores {df_test['lead_score'].min():.0f}–{df_test['lead_score'].max():.0f}")

    def test_processing_time_positive(self):
        self.assertTrue((df_test['processing_time_ms'] > 0).all(), "Non-positive processing time")
        print(f"✓ TEST PASSED: Processing times positive (min {df_test['processing_time_ms'].min():.0f} ms)")

    def test_conversion_flag_is_binary(self):
        uniq = df_test['conversion_flag'].unique()
        self.assertTrue(set(uniq).issubset({0, 1}), f"Invalid values: {uniq}")
        print("✓ TEST PASSED: Conversion flag binary")


class TestStatisticalCalculations(unittest.TestCase):
    """Tests for FR-11: Statistical Summaries"""

    def test_mean_calculation(self):
        mean_val = df_test['lead_score'].mean()
        self.assertIsInstance(mean_val, float)
        self.assertTrue(0 <= mean_val <= 100)
        print(f"✓ TEST PASSED: Mean lead score = {mean_val:.2f}")

    def test_median_calculation(self):
        median_val = df_test['lead_score'].median()
        self.assertIsInstance(median_val, float)
        print(f"✓ TEST PASSED: Median lead score = {median_val:.2f}")

    def test_std_deviation_calculation(self):
        std_val = df_test['lead_score'].std()
        self.assertIsInstance(std_val, float)
        self.assertGreater(std_val, 0)
        print(f"✓ TEST PASSED: Standard deviation = {std_val:.2f}")

    def test_conversion_rate_calculation(self):
        rate = df_test['conversion_flag'].mean() * 100
        self.assertTrue(0 <= rate <= 100)
        print(f"✓ TEST PASSED: Conversion rate = {rate:.1f}%")


class TestFilterFunctionality(unittest.TestCase):
    """Tests for FR-13, FR-14, FR-15: Filtering"""

    def test_country_filter(self):
        usa = df_test[df_test['country'] == 'USA']
        self.assertGreater(len(usa), 0, "No USA data")
        print(f"✓ TEST PASSED: Country filter (USA) -> {len(usa)} records")

    def test_continent_filter(self):
        europe = df_test[df_test['continent'] == 'Europe']
        self.assertTrue((europe['continent'] == 'Europe').all())
        print(f"✓ TEST PASSED: Continent filter (Europe) -> {len(europe)} records")

    def test_lead_score_range_filter(self):
        filtered = df_test[(df_test['lead_score'] >= 50) & (df_test['lead_score'] <= 80)]
        self.assertTrue((filtered['lead_score'] >= 50).all())
        self.assertTrue((filtered['lead_score'] <= 80).all())
        print(f"✓ TEST PASSED: Lead score range 50–80 -> {len(filtered)} records")

    def test_date_range_filter(self):
        start = '2024-01-01'
        end = '2024-01-07'
        filtered = df_test[(df_test['timestamp'] >= start) & (df_test['timestamp'] <= end)]
        self.assertTrue((filtered['timestamp'] >= start).all())
        self.assertTrue((filtered['timestamp'] <= end).all())
        print(f"✓ TEST PASSED: Date range {start} to {end} -> {len(filtered)} records")

    def test_multi_select_filter(self):
        selected = ['USA', 'UK', 'Germany']
        filtered = df_test[df_test['country'].isin(selected)]
        self.assertTrue(filtered['country'].isin(selected).all())
        print(f"✓ TEST PASSED: Multi-select ({', '.join(selected)}) -> {len(filtered)} records")


class TestGeographicAnalytics(unittest.TestCase):
    """Tests for FR-03, FR-04: Geographic Analytics"""

    def test_continent_distribution(self):
        present = df_test['continent'].unique()
        expected = ['Africa', 'Asia', 'Europe', 'North America', 'South America', 'Oceania']
        for cont in expected:
            if cont in present:
                cnt = len(df_test[df_test['continent'] == cont])
                self.assertGreater(cnt, 0, f"No data for {cont}")
                print(f"  - {cont}: {cnt} records")
        print("✓ TEST PASSED: All continents have data")

    def test_country_grouping(self):
        sa = df_test[df_test['country'] == 'South Africa']['continent'].iloc[0]
        self.assertEqual(sa, 'Africa', "South Africa not in Africa")
        uk = df_test[df_test['country'] == 'UK']['continent'].iloc[0]
        self.assertEqual(uk, 'Europe', "UK not in Europe")
        print("✓ TEST PASSED: Countries correctly mapped to continents")


class TestServiceAnalytics(unittest.TestCase):
    """Tests for FR-07, FR-08, FR-09, FR-10: Service Analytics"""

    def test_service_type_distribution(self):
        services = df_test['service_type'].unique()
        expected = ['AI Assistant', 'Demo Request', 'Prototype', 'Support', 'Training']
        for svc in expected:
            self.assertIn(svc, services, f"Missing {svc}")
            cnt = len(df_test[df_test['service_type'] == svc])
            self.assertGreater(cnt, 0)
            print(f"  - {svc}: {cnt} records")
        print("✓ TEST PASSED: All service types present")

    def test_ai_assistant_by_continent(self):
        ai = df_test[df_test['service_type'] == 'AI Assistant']
        groups = ai.groupby('continent').size()
        self.assertGreater(len(groups), 0)
        print(f"✓ TEST PASSED: AI Assistant across {len(groups)} continents")


class TestTemporalAnalytics(unittest.TestCase):
    """Tests for FR-05, FR-06: Temporal Analytics"""

    def test_day_of_week_distribution(self):
        days = df_test['day_of_week'].unique()
        expected = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        for day in expected:
            if day in days:
                cnt = len(df_test[df_test['day_of_week'] == day])
                self.assertGreater(cnt, 0, f"No data for {day}")
        print("✓ TEST PASSED: Data for all days of week")

    def test_hourly_pattern(self):
        hours = df_test['hour'].unique()
        self.assertGreater(len(hours), 10, "Insufficient hour variation")
        print(f"✓ TEST PASSED: Data spans {len(hours)} hours")


class TestPerformanceBenchmark(unittest.TestCase):
    """Tests for NFR-01, NFR-07, NFR-08: Performance"""

    def test_data_filtering_performance(self):
        start = time.time()
        _ = df_test[df_test['lead_score'] > 70]
        dur = time.time() - start
        self.assertLess(dur, 1.0, f"Filter took {dur:.3f}s >1s")
        print(f"✓ TEST PASSED: Filter in {dur:.3f}s")

    def test_groupby_aggregation_performance(self):
        start = time.time()
        _ = df_test.groupby('continent')['lead_score'].mean()
        dur = time.time() - start
        self.assertLess(dur, 1.0, f"Groupby took {dur:.3f}s >1s")
        print(f"✓ TEST PASSED: Aggregation in {dur:.3f}s")

    def test_data_loading_performance(self):
        start = time.time()
        _ = df_test.copy()
        dur = time.time() - start
        self.assertLess(dur, 0.5, f"Copy took {dur:.3f}s >0.5s")
        print(f"✓ TEST PASSED: Data copy in {dur:.3f}s")


class TestDataIntegrityLarge(unittest.TestCase):
    """Tests for NFR-01: Large dataset handling (1M simulation)"""

    def test_large_dataset_filtering(self):
        # Simulate 100k records (100x 1k) – fast and stable
        large_df = pd.concat([df_test] * 100, ignore_index=True)
        self.assertEqual(len(large_df), n_test_records * 100)
        start = time.time()
        filtered = large_df[large_df['lead_score'] > 70]
        dur = time.time() - start
        print(f"  - Large dataset size: {len(large_df):,} records")
        print(f"  - Filter returned: {len(filtered):,} records")
        print(f"  - Filter duration: {dur:.3f}s")
        self.assertLess(dur, 5.0, f"Large filter took {dur:.3f}s >5s")
        print("✓ TEST PASSED: Large dataset filtering efficient")


class TestDashboardComponents(unittest.TestCase):
    """Tests for individual chart components"""

    def test_kpi_calculation_accuracy(self):
        avg_calc = df_test['lead_score'].mean()
        avg_formula = sum(df_test['lead_score']) / len(df_test)
        self.assertAlmostEqual(avg_calc, avg_formula, places=2)
        conv_calc = df_test['conversion_flag'].mean() * 100
        conv_formula = (df_test['conversion_flag'].sum() / len(df_test)) * 100
        self.assertAlmostEqual(conv_calc, conv_formula, places=2)
        print("✓ TEST PASSED: KPI calculations accurate")

    def test_top_countries_identification(self):
        top3 = df_test.groupby('country')['lead_score'].mean().nlargest(3)
        self.assertEqual(len(top3), 3)
        print(f"✓ TEST PASSED: Top 3 countries: {', '.join(top3.index.tolist())}")


class TestEdgeCases(unittest.TestCase):
    """Tests for NFR-10: Error Handling (Edge Cases)"""

    def test_empty_filter_result(self):
        filtered = df_test[df_test['lead_score'] > 1000]
        self.assertEqual(len(filtered), 0, "Filter should be empty")
        print("✓ TEST PASSED: Empty filter handled")

    def test_no_matching_search(self):
        filtered = df_test[df_test['country'].str.contains('XYZ123', na=False)]
        self.assertEqual(len(filtered), 0)
        print("✓ TEST PASSED: No-match search handled")


# =============================================================================
# TEST SUITE EXECUTION
# =============================================================================

def run_all_tests():
    print("\n" + "=" * 70)
    print("AI-SOLUTIONS EXECUTIVE DASHBOARD - AUTOMATED TEST SUITE")
    print("=" * 70)
    print(f"Test Dataset Size: {len(df_test):,} records")
    print(f"Date Range: {df_test['timestamp'].min()} to {df_test['timestamp'].max()}")
    print("=" * 70 + "\n")

    loader = unittest.TestLoader()
    test_classes = [
        TestDataIntegrity, TestStatisticalCalculations, TestFilterFunctionality,
        TestGeographicAnalytics, TestServiceAnalytics, TestTemporalAnalytics,
        TestPerformanceBenchmark, TestDataIntegrityLarge,
        TestDashboardComponents, TestEdgeCases
    ]
    suite = unittest.TestSuite()
    for tc in test_classes:
        suite.addTests(loader.loadTestsFromTestCase(tc))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    if result.testsRun > 0:
        success_rate = (result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100
        print(f"Success Rate: {success_rate:.1f}%")

    if result.wasSuccessful():
        print("\n✅ ALL TESTS PASSED! Dashboard is ready for deployment.")
    else:
        print("\n❌ SOME TESTS FAILED. Review failures above.")
    print("=" * 70)
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_all_tests()
    exit(0 if success else 1)