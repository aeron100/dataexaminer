"""Tests for anomaly detectors."""
import numpy as np
import pandas as pd
import pytest

from dataexaminer.detectors.categorical import RareCategoryDetector
from dataexaminer.detectors.datetime_col import DatetimeAnomalyDetector
from dataexaminer.detectors.numeric import IQRAnomalyDetector


class TestIQRAnomalyDetector:
    def test_detects_outliers(self, numeric_series):
        detector = IQRAnomalyDetector()
        count, detail = detector.detect(numeric_series)
        assert count == 2
        assert "IQR outlier" in detail

    def test_no_outliers_in_clean_data(self):
        series = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
        count, detail = IQRAnomalyDetector().detect(series)
        assert count == 0
        assert detail == "—"

    def test_handles_all_same_values(self):
        series = pd.Series([5.0] * 50)
        count, _ = IQRAnomalyDetector().detect(series)
        assert count == 0

    def test_handles_all_nan(self):
        series = pd.Series([np.nan] * 10, dtype=float)
        count, _ = IQRAnomalyDetector().detect(series)
        assert count == 0

    def test_supports_numeric(self):
        assert IQRAnomalyDetector().supports(pd.Series([1, 2, 3]))

    def test_does_not_support_strings(self):
        assert not IQRAnomalyDetector().supports(pd.Series(["a", "b"]))


class TestRareCategoryDetector:
    def test_detects_rare_categories(self, categorical_series):
        count, detail = RareCategoryDetector(threshold_pct=5.0).detect(categorical_series)
        assert count == 3
        assert "rare" in detail

    def test_no_rare_categories(self):
        series = pd.Series(["A"] * 50 + ["B"] * 50)
        count, detail = RareCategoryDetector().detect(series)
        assert count == 0
        assert detail == "—"

    def test_handles_all_nan(self):
        series = pd.Series([None, None, None])
        count, _ = RareCategoryDetector().detect(series)
        assert count == 0

    def test_invalid_threshold_raises(self):
        with pytest.raises(ValueError):
            RareCategoryDetector(threshold_pct=0)

    def test_supports_object_dtype(self):
        assert RareCategoryDetector().supports(pd.Series(["a", "b"]))

    def test_does_not_support_numeric(self):
        assert not RareCategoryDetector().supports(pd.Series([1.0, 2.0]))


class TestDatetimeAnomalyDetector:
    def test_detects_large_gap(self, datetime_series):
        count, detail = DatetimeAnomalyDetector(gap_multiplier=5.0).detect(datetime_series)
        assert count >= 1
        assert "gap" in detail.lower()

    def test_no_anomaly_in_regular_series(self):
        series = pd.Series(pd.date_range("2024-01-01", periods=20, freq="D"))
        count, _ = DatetimeAnomalyDetector().detect(series)
        assert count == 0

    def test_detects_out_of_range_date(self):
        series = pd.Series(
            [pd.Timestamp("1800-01-01"), pd.Timestamp("2024-06-01"), pd.Timestamp("2024-06-02")]
        )
        count, detail = DatetimeAnomalyDetector().detect(series)
        assert count >= 1
        assert "1900" in detail

    def test_handles_single_value(self):
        series = pd.Series([pd.Timestamp("2024-01-01")])
        count, _ = DatetimeAnomalyDetector().detect(series)
        assert count == 0

    def test_handles_all_nan(self):
        series = pd.Series([pd.NaT, pd.NaT])
        count, _ = DatetimeAnomalyDetector().detect(series)
        assert count == 0

    def test_supports_datetime(self):
        s = pd.Series(pd.date_range("2024-01-01", periods=5))
        assert DatetimeAnomalyDetector().supports(s)

    def test_does_not_support_numeric(self):
        assert not DatetimeAnomalyDetector().supports(pd.Series([1, 2, 3]))
