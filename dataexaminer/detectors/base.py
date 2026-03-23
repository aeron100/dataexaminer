"""Abstract base class for anomaly detectors."""
from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class AnomalyDetector(ABC):
    @abstractmethod
    def supports(self, series: pd.Series) -> bool:
        """Return True if this detector applies to the given series."""

    @abstractmethod
    def detect(self, series: pd.Series) -> tuple[int, str]:
        """
        Analyse the series and return (anomaly_count, human_readable_detail).
        Receives the full series including NaN values.
        """
