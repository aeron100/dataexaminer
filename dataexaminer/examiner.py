"""Core orchestrator: DataExaminer."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from dataexaminer.detectors import AnomalyDetector, default_detectors
from dataexaminer.formatters import DictFormatter, ResultFormatter
from dataexaminer.loader import DataLoader
from dataexaminer.models import ColumnSummary, ExaminerReport


def _infer_kind(series: pd.Series) -> str:
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    # Covers object, StringDtype, CategoricalDtype, and any other non-numeric type
    return "categorical"


class DataExaminer:
    """
    Examines a DataFrame column-by-column and returns an ExaminerReport.

    Parameters
    ----------
    detectors:
        Ordered list of AnomalyDetector instances to try per column.
        The first detector whose ``supports()`` returns True is used.
        Defaults to [IQRAnomalyDetector, RareCategoryDetector, DatetimeAnomalyDetector].
    formatter:
        ResultFormatter used by ``examine_file`` and the ``examine()`` convenience.
        Defaults to DictFormatter.
    """

    def __init__(
        self,
        detectors: list[AnomalyDetector] | None = None,
        formatter: ResultFormatter | None = None,
    ) -> None:
        self._detectors = detectors if detectors is not None else default_detectors()
        self._formatter = formatter if formatter is not None else DictFormatter()
        self._loader = DataLoader()

    def examine(self, df: pd.DataFrame, source: str = "<DataFrame>") -> ExaminerReport:
        """Examine a DataFrame and return a structured ExaminerReport."""
        summaries: list[ColumnSummary] = []

        for col_name in df.columns:
            series = df[col_name]
            kind = _infer_kind(series)
            record_count = len(series)
            missing_count = int(series.isna().sum())
            missing_pct = round(missing_count / record_count * 100, 2) if record_count else 0.0

            anomaly_count, anomaly_detail = self._run_detectors(series)

            summaries.append(
                ColumnSummary(
                    column_name=str(col_name),
                    dtype=str(series.dtype),
                    kind=kind,
                    record_count=record_count,
                    missing_count=missing_count,
                    missing_pct=missing_pct,
                    anomaly_count=anomaly_count,
                    anomaly_detail=anomaly_detail,
                )
            )

        return ExaminerReport(
            source=source,
            row_count=len(df),
            col_count=len(df.columns),
            columns=summaries,
        )

    def examine_file(self, path: str | Path) -> ExaminerReport:
        """Load a CSV or Excel file, then examine it."""
        df, source = self._loader.load(path)
        return self.examine(df, source=source)

    def _run_detectors(self, series: pd.Series) -> tuple[int, str]:
        for detector in self._detectors:
            if detector.supports(series):
                return detector.detect(series)
        return 0, "—"
