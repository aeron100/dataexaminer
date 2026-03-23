"""IQR-based outlier detector for numeric columns."""
from __future__ import annotations

import pandas as pd

from dataexaminer.detectors.base import AnomalyDetector


class IQRAnomalyDetector(AnomalyDetector):
    """Flags values outside the Tukey IQR fence (Q1 ± 1.5 × IQR)."""

    def __init__(self, iqr_multiplier: float = 1.5) -> None:
        self._multiplier = iqr_multiplier

    def supports(self, series: pd.Series) -> bool:
        return pd.api.types.is_numeric_dtype(series)

    def detect(self, series: pd.Series) -> tuple[int, str]:
        clean = series.dropna()
        if clean.empty or clean.nunique() <= 1:
            return 0, "—"

        q1, q3 = clean.quantile(0.25), clean.quantile(0.75)
        iqr = q3 - q1

        if iqr == 0:
            return 0, "—"

        lower = q1 - self._multiplier * iqr
        upper = q3 + self._multiplier * iqr
        outliers = clean[(clean < lower) | (clean > upper)]
        count = len(outliers)

        if count == 0:
            return 0, "—"

        detail = (
            f"{count} IQR outlier{'s' if count != 1 else ''} "
            f"(fence: {lower:.4g} – {upper:.4g})"
        )
        return count, detail
