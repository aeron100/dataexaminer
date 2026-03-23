"""Formatter that produces a human-readable tabular string."""
from __future__ import annotations

from dataexaminer.formatters.base import ResultFormatter
from dataexaminer.models import ExaminerReport

_HEADERS = ["Column", "Dtype", "Kind", "Records", "Missing", "Miss%", "Anomalies", "Detail"]
_COL_KEYS = ["column_name", "dtype", "kind", "record_count", "missing_count", "missing_pct", "anomaly_count", "anomaly_detail"]


class ConsoleFormatter(ResultFormatter):
    """Returns a formatted string suitable for printing to stdout."""

    def format(self, report: ExaminerReport) -> str:
        rows = [
            [
                col.column_name,
                col.dtype,
                col.kind,
                f"{col.record_count:,}",
                f"{col.missing_count:,}",
                f"{col.missing_pct:.1f}%",
                f"{col.anomaly_count:,}",
                col.anomaly_detail,
            ]
            for col in report.columns
        ]

        widths = [len(h) for h in _HEADERS]
        for row in rows:
            for i, cell in enumerate(row):
                widths[i] = max(widths[i], len(cell))

        sep = "  ".join("-" * w for w in widths)
        header_line = "  ".join(h.ljust(widths[i]) for i, h in enumerate(_HEADERS))

        lines = [
            f"DataExaminer Report — {report.source}",
            f"Examined: {report.examined_at.strftime('%Y-%m-%d %H:%M:%S')}   "
            f"Rows: {report.row_count:,}   Cols: {report.col_count:,}",
            "",
            header_line,
            sep,
        ]

        for row in rows:
            lines.append("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)))

        return "\n".join(lines)
