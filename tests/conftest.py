"""Shared fixtures for dataexaminer tests."""
import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def numeric_series():
    """Series with clear IQR outliers."""
    values = list(range(1, 101)) + [1000, -500]
    return pd.Series(values, dtype=float, name="revenue")


@pytest.fixture
def categorical_series():
    """Series with rare categories."""
    common = ["A"] * 80 + ["B"] * 15
    rare = ["TYPO", "??", "X"]
    return pd.Series(common + rare, name="category")


@pytest.fixture
def datetime_series():
    """Series with a large gap anomaly."""
    base = pd.date_range("2024-01-01", periods=10, freq="D")
    gap = pd.Timestamp("2024-06-01")  # ~5 months gap
    return pd.Series(list(base) + [gap], name="order_date")


@pytest.fixture
def sample_df(numeric_series, categorical_series, datetime_series):
    return pd.DataFrame(
        {
            "revenue": numeric_series,
            "category": categorical_series,
            "order_date": datetime_series.reindex(range(102), fill_value=pd.NaT),
            "notes": pd.Series([None] * 102),  # fully missing
        }
    )
