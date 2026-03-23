"""Rare-category detector for categorical / object columns."""
from __future__ import annotations

import pandas as pd

from dataexaminer.detectors.base import AnomalyDetector


class RareCategoryDetector(AnomalyDetector):
    """
    Flags values that belong to rare categories.
    A category is 'rare' if its frequency falls below `threshold_pct`
    percent of the non-null row count (minimum 1 occurrence).
    """

    def __init__(self, threshold_pct: float = 1.0) -> None:
        if not (0 < threshold_pct < 100):
            raise ValueError("threshold_pct must be between 0 and 100 (exclusive).")
        self._threshold_pct = threshold_pct

    def supports(self, series: pd.Series) -> bool:
        return not pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_datetime64_any_dtype(series)

    def detect(self, series: pd.Series) -> tuple[int, str]:
        clean = series.dropna()
        if clean.empty:
            return 0, "—"

        threshold = max(1, self._threshold_pct / 100 * len(clean))
        counts = clean.value_counts()
        rare_labels = counts[counts < threshold].index.tolist()

        if not rare_labels:
            return 0, "—"

        affected = clean[clean.isin(rare_labels)]
        count = len(affected)
        label_preview = rare_labels[:3]
        preview_str = ", ".join(f"'{v}'" for v in label_preview)
        if len(rare_labels) > 3:
            preview_str += f", … (+{len(rare_labels) - 3} more)"

        detail = (
            f"{count} value{'s' if count != 1 else ''} in rare "
            f"categor{'ies' if len(rare_labels) != 1 else 'y'} "
            f"(<{self._threshold_pct}%): [{preview_str}]"
        )
        return count, detail
