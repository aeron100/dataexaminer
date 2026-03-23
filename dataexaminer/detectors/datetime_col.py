"""Datetime gap and range anomaly detector."""
from __future__ import annotations

import pandas as pd

from dataexaminer.detectors.base import AnomalyDetector

_MIN_YEAR = 1900
_MAX_YEAR = 2100


class DatetimeAnomalyDetector(AnomalyDetector):
    """
    Detects two classes of datetime anomalies:
    1. Gaps between consecutive timestamps that exceed `gap_multiplier` × median gap.
    2. Dates outside the plausible range [1900, 2100] (likely parsing errors).
    """

    def __init__(self, gap_multiplier: float = 5.0) -> None:
        self._gap_multiplier = gap_multiplier

    def supports(self, series: pd.Series) -> bool:
        return pd.api.types.is_datetime64_any_dtype(series)

    def detect(self, series: pd.Series) -> tuple[int, str]:
        clean = series.dropna().sort_values()
        if clean.empty:
            return 0, "—"

        anomalies: set[int] = set()
        parts: list[str] = []

        # Range check
        out_of_range = clean[(clean.dt.year < _MIN_YEAR) | (clean.dt.year > _MAX_YEAR)]
        if not out_of_range.empty:
            anomalies.update(out_of_range.index)
            parts.append(f"{len(out_of_range)} date(s) outside {_MIN_YEAR}–{_MAX_YEAR}")

        # Gap check (requires at least 2 points)
        if len(clean) >= 2:
            gaps = clean.diff().dropna()
            median_gap = gaps.median()
            if median_gap and median_gap.total_seconds() > 0:
                threshold = median_gap * self._gap_multiplier
                large_gaps = gaps[gaps > threshold]
                if not large_gaps.empty:
                    anomalies.update(large_gaps.index)
                    largest = large_gaps.max()
                    parts.append(
                        f"{len(large_gaps)} gap(s) >{self._gap_multiplier}× median "
                        f"(median: {_fmt_td(median_gap)}, largest: {_fmt_td(largest)})"
                    )

        count = len(anomalies)
        if count == 0:
            return 0, "—"

        return count, "; ".join(parts)


def _fmt_td(td: pd.Timedelta) -> str:
    total_seconds = int(td.total_seconds())
    if total_seconds >= 86400:
        return f"{total_seconds // 86400}d"
    if total_seconds >= 3600:
        return f"{total_seconds // 3600}h"
    if total_seconds >= 60:
        return f"{total_seconds // 60}m"
    return f"{total_seconds}s"
