from __future__ import annotations

import pandas as pd

from autonarrator.data.profiler import ColumnType, detect_column_types, profile_data


def test_detect_column_types_classifies_numeric_and_categorical(mixed_df: pd.DataFrame) -> None:
    types = detect_column_types(mixed_df)
    assert types["sales"] == ColumnType.NUMERIC
    assert types["price"] == ColumnType.NUMERIC
    assert types["product"] == ColumnType.CATEGORICAL
    assert types["category"] == ColumnType.CATEGORICAL


def test_detect_column_types_flags_datetime_by_name() -> None:
    df = pd.DataFrame({"order_date": ["2024-01-01", "2024-01-02"], "value": [1, 2]})
    types = detect_column_types(df)
    assert types["order_date"] == ColumnType.DATETIME


def test_detect_column_types_flags_high_cardinality_text() -> None:
    df = pd.DataFrame({"notes": [f"unique note {i}" for i in range(20)]})
    types = detect_column_types(df)
    assert types["notes"] == ColumnType.TEXT


def test_profile_data_matches_column_type_vocabulary(mixed_df: pd.DataFrame) -> None:
    """Regression test: profiling and column-typing must agree on the same
    vocabulary end to end (this was previously broken -- see CHANGELOG)."""
    profile = profile_data(mixed_df)
    types = detect_column_types(mixed_df)

    numeric_cols = [c for c, t in types.items() if t == ColumnType.NUMERIC]
    assert numeric_cols, "expected at least one numeric column to be detected"
    for col in numeric_cols:
        assert col in profile.numeric_summary

    categorical_cols = [c for c, t in types.items() if t == ColumnType.CATEGORICAL]
    assert categorical_cols, "expected at least one categorical column to be detected"
    for col in categorical_cols:
        assert col in profile.categorical_summary


def test_profile_data_missing_percentage(mixed_df: pd.DataFrame) -> None:
    profile = profile_data(mixed_df)
    assert profile.missing_values["sales"] == 1
    assert profile.missing_percentage > 0
