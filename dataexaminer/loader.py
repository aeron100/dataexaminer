"""Loads CSV and Excel files into pandas DataFrames."""
from __future__ import annotations

from pathlib import Path

import pandas as pd


class DataLoaderError(Exception):
    pass


class DataLoader:
    SUPPORTED = {".csv", ".xlsx", ".xls"}

    def load(self, path: str | Path) -> tuple[pd.DataFrame, str]:
        """
        Load a file and return (DataFrame, source_label).
        Raises DataLoaderError for unsupported formats or missing files.
        """
        path = Path(path)

        if not path.exists():
            raise DataLoaderError(f"File not found: {path}")

        suffix = path.suffix.lower()
        if suffix not in self.SUPPORTED:
            raise DataLoaderError(
                f"Unsupported file format '{suffix}'. "
                f"Supported: {', '.join(sorted(self.SUPPORTED))}"
            )

        try:
            if suffix == ".csv":
                df = pd.read_csv(path)
            else:
                df = pd.read_excel(path)
        except Exception as exc:
            raise DataLoaderError(f"Failed to read {path}: {exc}") from exc

        return df, path.name
