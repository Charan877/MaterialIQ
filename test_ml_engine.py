import datetime
import sqlite3
import unittest

import pandas as pd

from ml.baseline_models import (
    linear_trend_forecast,
    moving_average_forecast,
    naive_forecast,
)
from ml.data_preparation import load_material_price_series, validate_series
from ml.evaluation import calculate_metrics, evaluate_baselines
from ml.forecast_engine import assess_data_freshness, build_material_forecast


class BaselineModelTests(unittest.TestCase):
    def test_naive_forecast_repeats_last_value(self):
        self.assertEqual(naive_forecast([10, 12, 15], 2).tolist(), [15.0, 15.0])

    def test_moving_average_uses_recent_window(self):
        self.assertEqual(moving_average_forecast([10, 20, 30, 40], 1, 3).tolist(), [30.0])

    def test_linear_trend_extrapolates(self):
        dates = pd.to_datetime(["2026-01-01", "2026-01-02", "2026-01-03"])
        future = pd.to_datetime(["2026-01-04"])
        prediction = linear_trend_forecast([10, 20, 30], dates, future)
        self.assertAlmostEqual(prediction[0], 40.0, places=6)

    def test_metrics(self):
        metrics = calculate_metrics([100, 110], [90, 120])
        self.assertAlmostEqual(metrics["mae"], 10.0)
        self.assertAlmostEqual(metrics["rmse"], 10.0)
        self.assertAlmostEqual(metrics["mape"], (10 + 100 * 10 / 110) / 2, places=5)

    def test_chronological_evaluation(self):
        frame = pd.DataFrame({
            "date": pd.date_range("2026-01-01", periods=6, freq="D"),
            "price": [10, 11, 12, 13, 14, 15],
        })
        result = evaluate_baselines(frame, test_size=2)
        self.assertEqual(result["training_observations"], 4)
        self.assertEqual(result["testing_observations"], 2)
        self.assertEqual(result["test_start_date"], "2026-01-05")


class DataPreparationTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript("""
            CREATE TABLE materials (id INTEGER PRIMARY KEY, name TEXT, category TEXT);
            CREATE TABLE price_records (
                id INTEGER PRIMARY KEY, material_id INTEGER, supplier_id INTEGER,
                price REAL, unit TEXT, recorded_date TEXT, is_sample INTEGER
            );
            INSERT INTO materials VALUES (1, 'Test Granite', 'Granite');
            INSERT INTO price_records VALUES
                (1, 1, 1, 100, 'sq.ft', '2026-01-01', 1),
                (2, 1, 2, 110, 'sq.ft', '2026-01-01', 1),
                (3, 1, 1, 105, 'sq.ft', '2026-01-08', 0),
                (4, 1, 1, 108, 'sq.ft', '2026-01-15', 0);
        """)

    def tearDown(self):
        self.conn.close()

    def test_daily_median_and_origin(self):
        result = load_material_price_series(self.conn, 1)
        self.assertEqual(result["raw_observations"], 4)
        self.assertEqual(result["unique_dates"], 3)
        self.assertEqual(result["data_origin"], "mixed")
        self.assertEqual(result["series"]["price"].tolist(), [105.0, 105.0, 108.0])

    def test_exclude_sample_records(self):
        result = load_material_price_series(self.conn, 1, include_sample=False)
        self.assertEqual(result["raw_observations"], 2)
        self.assertEqual(result["data_origin"], "verified_only")

    def test_supplier_specific_series(self):
        result = load_material_price_series(self.conn, 1, supplier_id=1)
        self.assertEqual(result["raw_observations"], 3)
        self.assertEqual(result["aggregation"], "supplier-specific")

    def test_build_forecast_marks_sample_data(self):
        # Add enough dated points for holdout evaluation.
        self.conn.executemany(
            "INSERT INTO price_records VALUES (?, 1, 1, ?, 'sq.ft', ?, 1)",
            [
                (5, 111, "2026-01-22"),
                (6, 113, "2026-01-29"),
            ],
        )
        result = build_material_forecast(self.conn, 1, horizon_days=7)
        self.assertEqual(result["status"], "ok")
        self.assertIn("DEMONSTRATION DATA", result["warning"])
        self.assertIsNotNone(result["evaluation"])
        self.assertEqual(len(result["forecasts"]), 21)

    def test_validate_series_rejects_too_few(self):
        frame = pd.DataFrame({"date": pd.to_datetime(["2026-01-01"]), "price": [10]})
        valid, _ = validate_series(frame, minimum_points=3)
        self.assertFalse(valid)


class DataFreshnessAndIntegrityAuditTests(unittest.TestCase):
    """Audit tests for Stage 2.1: Freshness, Stale Data, Horizon, and Origin Integrity."""

    def test_fresh_data_assessment(self):
        current = datetime.date(2026, 11, 16)
        recent_quote = datetime.date(2026, 11, 10)  # 6 days ago (< 30)
        freshness = assess_data_freshness(recent_quote, current_date=current, freshness_threshold_days=30)
        self.assertEqual(freshness["status"], "FRESH")
        self.assertEqual(freshness["days_since_latest"], 6)

    def test_stale_data_assessment(self):
        current = datetime.date(2026, 11, 16)
        stale_quote = datetime.date(2026, 10, 4)  # 43 days ago (> 30)
        freshness = assess_data_freshness(stale_quote, current_date=current, freshness_threshold_days=30)
        self.assertEqual(freshness["status"], "STALE")
        self.assertEqual(freshness["days_since_latest"], 43)
        self.assertIn("Historical quotation data is stale", freshness["message"])

    def test_insufficient_data_freshness(self):
        freshness = assess_data_freshness(None)
        self.assertEqual(freshness["status"], "INSUFFICIENT")
        self.assertIsNone(freshness["days_since_latest"])

    def test_forecast_dates_after_last_observation(self):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.executescript("""
            CREATE TABLE materials (id INTEGER PRIMARY KEY, name TEXT, category TEXT);
            CREATE TABLE price_records (
                id INTEGER PRIMARY KEY, material_id INTEGER, supplier_id INTEGER,
                price REAL, unit TEXT, recorded_date TEXT, is_sample INTEGER
            );
            INSERT INTO materials VALUES (1, 'Teak Wood', 'Timber');
            INSERT INTO price_records VALUES
                (1, 1, 1, 100, 'sq.ft', '2026-10-01', 1),
                (2, 1, 1, 102, 'sq.ft', '2026-10-05', 1),
                (3, 1, 1, 104, 'sq.ft', '2026-10-10', 1);
        """)
        try:
            current = datetime.date(2026, 11, 16)
            result = build_material_forecast(conn, 1, horizon_days=7, as_of_date=current)
            self.assertEqual(result["status"], "ok")
            
            # Forecast begins strictly the day after the last observation (2026-10-10 + 1 = 2026-10-11)
            fd = result["forecast_dates"]
            self.assertEqual(fd["latest_historical_date"], "2026-10-10")
            self.assertEqual(fd["forecast_start_date"], "2026-10-11")
            self.assertEqual(fd["forecast_end_date"], "2026-10-17")
            self.assertEqual(fd["projection_type"], "historical_origin")

            # Stale status correctly assessed against current date
            freshness = result["freshness"]
            self.assertEqual(freshness["status"], "STALE")
            self.assertEqual(freshness["days_since_latest"], 37)
            self.assertIn("STALE DATA", result["warning"])
        finally:
            conn.close()

    def test_forecast_horizons_7_15_30(self):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.executescript("""
            CREATE TABLE materials (id INTEGER PRIMARY KEY, name TEXT, category TEXT);
            CREATE TABLE price_records (
                id INTEGER PRIMARY KEY, material_id INTEGER, supplier_id INTEGER,
                price REAL, unit TEXT, recorded_date TEXT, is_sample INTEGER
            );
            INSERT INTO materials VALUES (1, 'Teak Wood', 'Timber');
            INSERT INTO price_records VALUES
                (1, 1, 1, 100, 'sq.ft', '2026-10-01', 1),
                (2, 1, 1, 102, 'sq.ft', '2026-10-05', 1),
                (3, 1, 1, 104, 'sq.ft', '2026-10-10', 1);
        """)
        try:
            for h in (7, 15, 30):
                res = build_material_forecast(conn, 1, horizon_days=h)
                self.assertEqual(res["forecast_dates"]["horizon_days"], h)
                # 3 baseline models * h days
                self.assertEqual(len(res["forecasts"]), 3 * h)
        finally:
            conn.close()

    def test_supplier_isolation_audit(self):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.executescript("""
            CREATE TABLE materials (id INTEGER PRIMARY KEY, name TEXT, category TEXT);
            CREATE TABLE price_records (
                id INTEGER PRIMARY KEY, material_id INTEGER, supplier_id INTEGER,
                price REAL, unit TEXT, recorded_date TEXT, is_sample INTEGER
            );
            INSERT INTO materials VALUES (1, 'Marble', 'Stone');
            INSERT INTO price_records VALUES
                (1, 1, 10, 500, 'sq.ft', '2026-10-01', 1),
                (2, 1, 10, 520, 'sq.ft', '2026-10-05', 1),
                (3, 1, 10, 530, 'sq.ft', '2026-10-10', 1),
                (4, 1, 20, 999, 'sq.ft', '2026-10-02', 1);
        """)
        try:
            # Supplier 10 series should only contain 3 records and ignore supplier 20
            res = build_material_forecast(conn, 1, supplier_id=10, horizon_days=7)
            self.assertEqual(res["dataset"]["supplier_id"], 10)
            self.assertEqual(res["dataset"]["raw_observations"], 3)
            self.assertEqual(res["history"][-1]["price"], 530.0)
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
