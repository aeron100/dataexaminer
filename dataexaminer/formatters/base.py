"""Abstract base class for report formatters."""
from __future__ import annotations

from abc import ABC, abstractmethod

from dataexaminer.models import ExaminerReport


class ResultFormatter(ABC):
    @abstractmethod
    def format(self, report: ExaminerReport) -> object:
        """Convert an ExaminerReport to the formatter's output type."""
