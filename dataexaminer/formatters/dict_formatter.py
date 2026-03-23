"""Formatter that converts an ExaminerReport to a plain Python dict."""
from __future__ import annotations

import dataclasses

from dataexaminer.formatters.base import ResultFormatter
from dataexaminer.models import ExaminerReport


class DictFormatter(ResultFormatter):
    """Returns a JSON-serialisable dict mirroring the ExaminerReport structure."""

    def format(self, report: ExaminerReport) -> dict:
        raw = dataclasses.asdict(report)
        raw["examined_at"] = report.examined_at.isoformat()
        return raw
