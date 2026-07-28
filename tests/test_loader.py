from __future__ import annotations

import io

import pandas as pd
import pytest

from autonarrator.data.loader import CsvValidationError, load_csv


def test_load_csv_returns_dataframe(csv_bytes: io.BytesIO) -> None:
    df = load_csv(csv_bytes)
    assert isinstance(df, pd.DataFrame)
    assert df.shape == (8, 5)


def test_load_csv_strips_whitespace_from_headers() -> None:
    raw = io.BytesIO(b" a , b \n1,2\n3,4\n")
    df = load_csv(raw)
    assert list(df.columns) == ["a", "b"]


def test_load_csv_rejects_empty_file() -> None:
    with pytest.raises(CsvValidationError, match="empty"):
        load_csv(io.BytesIO(b""))


def test_load_csv_rejects_too_many_rows() -> None:
    raw = io.BytesIO(b"a\n" + b"1\n" * 10)
    with pytest.raises(CsvValidationError, match="row limit"):
        load_csv(raw, max_rows=5)


def test_load_csv_rejects_oversized_file() -> None:
    class FakeUpload(io.BytesIO):
        size = 999_999_999

    raw = FakeUpload(b"a,b\n1,2\n")
    with pytest.raises(CsvValidationError, match="upload limit"):
        load_csv(raw, max_upload_mb=1)


def test_load_csv_rejects_malformed_csv() -> None:
    # Mismatched quoting that pandas' default C parser cannot recover from.
    raw = io.BytesIO(b'a,b\n"unterminated,1\n')
    with pytest.raises(CsvValidationError):
        load_csv(raw)
