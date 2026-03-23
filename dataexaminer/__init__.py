"""
dataexaminer — Dataset summary and anomaly analysis library.

Quick start
-----------
>>> from dataexaminer import examine
>>> result = examine("data.csv")                      # returns dict
>>> examine("data.csv", output="console")             # prints table, returns str

>>> import pandas as pd
>>> df = pd.read_csv("data.csv")
>>> result = examine(df)

Custom detectors
----------------
>>> from dataexaminer import DataExaminer
>>> from dataexaminer.detectors import IQRAnomalyDetector
>>> examiner = DataExaminer(detectors=[IQRAnomalyDetector(iqr_multiplier=3.0)])
>>> report = examiner.examine(df)
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from dataexaminer.examiner import DataExaminer
from dataexaminer.formatters import ConsoleFormatter, DictFormatter
from dataexaminer.models import ColumnSummary, ExaminerReport

__all__ = [
    "examine",
    "DataExaminer",
    "ExaminerReport",
    "ColumnSummary",
    "DictFormatter",
    "ConsoleFormatter",
]

_FORMATTERS = {
    "dict": DictFormatter,
    "console": ConsoleFormatter,
}


def examine(
    source: str | Path | pd.DataFrame,
    output: str = "dict",
    **examiner_kwargs,
) -> dict | str:
    """
    Convenience wrapper around DataExaminer.

    Parameters
    ----------
    source:
        A file path (CSV / Excel) or a pandas DataFrame.
    output:
        ``"dict"`` (default) returns a plain dict.
        ``"console"`` returns a formatted table string (and prints it).
    **examiner_kwargs:
        Passed directly to ``DataExaminer()``, e.g. ``detectors=[...]``.

    Returns
    -------
    dict or str depending on ``output``.
    """
    if output not in _FORMATTERS:
        raise ValueError(f"Unknown output format '{output}'. Choose from: {list(_FORMATTERS)}")

    formatter = _FORMATTERS[output]()
    examiner = DataExaminer(formatter=formatter, **examiner_kwargs)

    if isinstance(source, pd.DataFrame):
        report = examiner.examine(source)
    else:
        report = examiner.examine_file(source)

    result = formatter.format(report)

    if output == "console":
        print(result)

    return result
