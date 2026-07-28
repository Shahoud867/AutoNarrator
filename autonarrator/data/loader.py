"""CSV ingestion with size and shape validation.

The original implementation called ``pd.read_csv`` directly on whatever was
uploaded, with an 800 MB Streamlit upload limit and no further checks. That
allows a single upload to exhaust server memory (a denial-of-service vector
on any shared deployment) and gave no useful feedback on malformed files.
This module enforces explicit limits and raises a domain-specific error with
an actionable message instead of letting a raw pandas/UnicodeDecodeError
bubble up to the user.
"""

from __future__ import annotations

import logging
from typing import BinaryIO

import pandas as pd

from autonarrator.config import settings

logger = logging.getLogger(__name__)

# Anything implementing a subset of the file-like protocol (a Streamlit
# UploadedFile, a plain file handle, or a path string) is acceptable input.
CsvSource = str | BinaryIO


class CsvValidationError(ValueError):
    """Raised when an uploaded CSV fails validation before/after parsing."""


def _size_in_mb(file_obj: CsvSource) -> float | None:
    """Best-effort file size lookup; returns None if unavailable (e.g. a bare path)."""
    size_attr = getattr(file_obj, "size", None)
    if isinstance(size_attr, int):
        return size_attr / (1024 * 1024)
    return None


def load_csv(
    file: CsvSource, *, max_upload_mb: int | None = None, max_rows: int | None = None
) -> pd.DataFrame:
    """Load and validate a CSV file into a DataFrame.

    Raises:
        CsvValidationError: if the file is too large, has too many rows,
            is empty, or cannot be parsed as CSV.
    """
    max_upload_mb = max_upload_mb if max_upload_mb is not None else settings.max_upload_mb
    max_rows = max_rows if max_rows is not None else settings.max_rows

    size_mb = _size_in_mb(file)
    if size_mb is not None and size_mb > max_upload_mb:
        raise CsvValidationError(
            f"File is {size_mb:.1f}MB, which exceeds the {max_upload_mb}MB upload limit. "
            "Please upload a smaller file or raise AUTONARRATOR_MAX_UPLOAD_MB."
        )

    try:
        df = pd.read_csv(file)
    except pd.errors.EmptyDataError as exc:
        raise CsvValidationError("The uploaded file is empty.") from exc
    except pd.errors.ParserError as exc:
        raise CsvValidationError(f"Could not parse file as CSV: {exc}") from exc
    except UnicodeDecodeError as exc:
        raise CsvValidationError(
            "Could not decode file as UTF-8. Please re-export the CSV with UTF-8 encoding."
        ) from exc

    if df.empty:
        raise CsvValidationError("The uploaded CSV has no rows.")

    if len(df) > max_rows:
        raise CsvValidationError(
            f"File has {len(df):,} rows, which exceeds the {max_rows:,} row limit. "
            "Please upload a smaller sample or raise AUTONARRATOR_MAX_ROWS."
        )

    # Normalize column names: strip whitespace and de-duplicate blanks so
    # downstream profiling/prompting never operates on ambiguous headers.
    df.columns = [str(col).strip() or f"column_{i}" for i, col in enumerate(df.columns)]

    logger.info("Loaded CSV: %d rows x %d columns", df.shape[0], df.shape[1])
    return df
