from dataexaminer.detectors.base import AnomalyDetector
from dataexaminer.detectors.categorical import RareCategoryDetector
from dataexaminer.detectors.datetime_col import DatetimeAnomalyDetector
from dataexaminer.detectors.numeric import IQRAnomalyDetector

__all__ = [
    "AnomalyDetector",
    "IQRAnomalyDetector",
    "RareCategoryDetector",
    "DatetimeAnomalyDetector",
]


def default_detectors() -> list[AnomalyDetector]:
    """Return the default ordered detector list used by DataExaminer."""
    return [IQRAnomalyDetector(), RareCategoryDetector(), DatetimeAnomalyDetector()]
