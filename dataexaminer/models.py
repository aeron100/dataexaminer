"""
Core data models for dataexaminer reports.
These are plain dataclasses with no pandas dependency.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ColumnSummary:
    column_name: str
    dtype: str
    kind: str           # "numeric" | "categorical" | "datetime" | "unknown"
    record_count: int   # total rows including NaN
    missing_count: int
    missing_pct: float  # 0.0 – 100.0
    anomaly_count: int
    anomaly_detail: str # human-readable, e.g. "12 IQR outliers (fence: 2.5 – 97.3)"


@dataclass
class ExaminerReport:
    source: str
    row_count: int
    col_count: int
    columns: list[ColumnSummary] = field(default_factory=list)
    examined_at: datetime = field(default_factory=datetime.now)
