"""Tests for DataExaminer."""
import pandas as pd
import pytest

from dataexaminer import DataExaminer
from dataexaminer.formatters import ConsoleFormatter, DictFormatter
from dataexaminer.models import ExaminerReport


class TestDataExaminer:
    def test_returns_examiner_report(self, sample_df):
        report = DataExaminer().examine(sample_df)
        assert isinstance(report, ExaminerReport)

    def test_column_count_matches(self, sample_df):
        report = DataExaminer().examine(sample_df)
        assert report.col_count == len(sample_df.columns)
        assert len(report.columns) == len(sample_df.columns)

    def test_row_count_matches(self, sample_df):
        report = DataExaminer().examine(sample_df)
        assert report.row_count == len(sample_df)

    def test_missing_count_fully_null_column(self, sample_df):
        report = DataExaminer().examine(sample_df)
        notes_summary = next(c for c in report.columns if c.column_name == "notes")
        assert notes_summary.missing_count == len(sample_df)
        assert notes_summary.missing_pct == 100.0

    def test_numeric_column_kind(self, sample_df):
        report = DataExaminer().examine(sample_df)
        revenue = next(c for c in report.columns if c.column_name == "revenue")
        assert revenue.kind == "numeric"

    def test_categorical_column_kind(self, sample_df):
        report = DataExaminer().examine(sample_df)
        cat = next(c for c in report.columns if c.column_name == "category")
        assert cat.kind == "categorical"

    def test_datetime_column_kind(self, sample_df):
        report = DataExaminer().examine(sample_df)
        dt = next(c for c in report.columns if c.column_name == "order_date")
        assert dt.kind == "datetime"

    def test_custom_source_label(self):
        df = pd.DataFrame({"x": [1, 2, 3]})
        report = DataExaminer().examine(df, source="my_source")
        assert report.source == "my_source"

    def test_empty_dataframe(self):
        df = pd.DataFrame()
        report = DataExaminer().examine(df)
        assert report.col_count == 0
        assert report.columns == []

    def test_dict_formatter_output(self, sample_df):
        examiner = DataExaminer(formatter=DictFormatter())
        report = examiner.examine(sample_df)
        result = DictFormatter().format(report)
        assert isinstance(result, dict)
        assert "columns" in result
        assert "examined_at" in result

    def test_console_formatter_output(self, sample_df):
        report = DataExaminer().examine(sample_df)
        result = ConsoleFormatter().format(report)
        assert isinstance(result, str)
        assert "DataExaminer Report" in result
        assert "revenue" in result
