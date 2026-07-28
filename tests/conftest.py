from __future__ import annotations

import io

import pandas as pd
import pytest


@pytest.fixture
def mixed_df() -> pd.DataFrame:
    """A small DataFrame with numeric, categorical, and missing values."""
    return pd.DataFrame(
        {
            "product": ["Laptop", "Phone", "Tablet", "Laptop", "Phone", "Laptop", "Phone", "Tablet"],
            "category": ["Electronics"] * 8,
            "sales": [1250, 2100, 800, 1300, None, 1400, 2200, 900],
            "price": [899.99, 699.99, 399.99, 899.99, 699.99, 899.99, 699.99, 399.99],
            "rating": [4.5, 4.2, 4.0, 4.6, 4.1, 4.4, 4.3, 3.9],
        }
    )


@pytest.fixture
def csv_bytes(mixed_df: pd.DataFrame) -> io.BytesIO:
    buf = io.BytesIO()
    mixed_df.to_csv(buf, index=False)
    buf.seek(0)
    return buf
