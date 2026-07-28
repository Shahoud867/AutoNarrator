"""Data profiling: shape, missing values, summary stats, and column typing.

Bug fixed here (see CHANGELOG): the original ``detect_column_types``
returned semantic labels (``"numeric"``, ``"categorical"``, ``"text"``)
while ``insight_generator.generate_prompt`` filtered on raw pandas dtype
strings (``"int64"``, ``"object"``, ...). Those vocabularies never
matched, so the OpenAI prompt path always reported zero numeric/categorical/
datetime columns regardless of the actual data. A single ``ColumnType``
enum is now the only vocabulary used anywhere in the pipeline.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

import numpy as np
import pandas as pd


class ColumnType(str, Enum):
    NUMERIC = "numeric"
    CATEGORICAL = "categorical"
    DATETIME = "datetime"
    TEXT = "text"
    OTHER = "other"


@dataclass
class DataProfile:
    """Structured summary of a DataFrame, used by both charts and insights."""

    shape: tuple[int, int]
    columns: list[str]
    dtypes: dict[str, str]
    missing_values: dict[str, int]
    numeric_summary: dict[str, Any] = field(default_factory=dict)
    categorical_summary: dict[str, Any] = field(default_factory=dict)

    @property
    def missing_percentage(self) -> float:
        rows, cols = self.shape
        total_cells = rows * cols
        if total_cells == 0:
            return 0.0
        return sum(self.missing_values.values()) / total_cells * 100


def detect_column_types(df: pd.DataFrame) -> dict[str, ColumnType]:
    """Classify each column into a :class:`ColumnType`.

    A column is treated as datetime if pandas already parsed it as such, or
    if its name suggests a date/time field (matching the heuristic the
    original insight generator used, now applied consistently).
    """
    types: dict[str, ColumnType] = {}
    for col in df.columns:
        series = df[col]
        name_lower = str(col).lower()

        if pd.api.types.is_datetime64_any_dtype(series):
            types[col] = ColumnType.DATETIME
        elif pd.api.types.is_numeric_dtype(series):
            types[col] = ColumnType.NUMERIC
        elif series.dtype == object and ("date" in name_lower or "time" in name_lower):
            types[col] = ColumnType.DATETIME
        elif series.dtype == object:
            # Low cardinality relative to row count reads as categorical;
            # high cardinality (e.g. free-text notes, IDs) reads as text.
            nunique = series.nunique(dropna=True)
            types[col] = ColumnType.CATEGORICAL if nunique < max(len(df), 1) * 0.5 else ColumnType.TEXT
        else:
            types[col] = ColumnType.OTHER
    return types


def profile_data(df: pd.DataFrame) -> DataProfile:
    """Generate a comprehensive, JSON-serializable data profile."""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    categorical_cols = df.select_dtypes(include=["object"]).columns

    return DataProfile(
        shape=df.shape,
        columns=list(df.columns),
        dtypes={str(col): str(dtype) for col, dtype in df.dtypes.items()},
        missing_values={str(col): int(count) for col, count in df.isnull().sum().items()},
        numeric_summary={str(k): v for k, v in df[numeric_cols].describe().to_dict().items()}
        if len(numeric_cols) > 0
        else {},
        categorical_summary={str(col): df[col].value_counts().head().to_dict() for col in categorical_cols},
    )
