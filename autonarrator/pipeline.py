"""Streamlit-free orchestration of the full CSV -> story pipeline.

Extracted from the original ``app.py``, which interleaved Streamlit calls,
business logic, and file I/O in one function -- making it impossible to
test or reuse (e.g. from a CLI or API) without a running Streamlit server.
"""

from __future__ import annotations

import logging
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from autonarrator.data.loader import CsvSource, load_csv
from autonarrator.data.profiler import ColumnType, DataProfile, detect_column_types, profile_data
from autonarrator.insights.engine import generate_insights
from autonarrator.narration.tts import NarrationResult, create_narrated_story
from autonarrator.visualization.charts import generate_charts

logger = logging.getLogger(__name__)


@dataclass
class StoryResult:
    dataframe: pd.DataFrame
    profile: DataProfile
    column_types: dict[str, ColumnType]
    chart_files: list[str]
    insights: str
    narration: NarrationResult
    session_dir: Path


def new_session_dir(base_dir: str | Path | None = None) -> Path:
    """Create a unique, isolated working directory for one pipeline run.

    Concurrent users of a hosted deployment previously shared the same
    ``output/``/``plots/`` paths and could overwrite each other's files;
    every pipeline run now gets its own UUID-named subdirectory.
    """
    root = Path(base_dir) if base_dir else Path(tempfile.gettempdir()) / "autonarrator"
    session_dir = root / uuid.uuid4().hex
    session_dir.mkdir(parents=True, exist_ok=True)
    return session_dir


def run_pipeline(
    file: CsvSource,
    *,
    api_key: str | None = None,
    voice_rate: int = 150,
    session_dir: Path | None = None,
) -> StoryResult:
    """Run the full CSV -> profile -> charts -> insights -> narration pipeline."""
    session_dir = session_dir or new_session_dir()

    df = load_csv(file)
    profile = profile_data(df)
    column_types = detect_column_types(df)

    chart_files = generate_charts(df, output_dir=session_dir / "plots")
    insights = generate_insights(profile, column_types, api_key=api_key)
    narration = create_narrated_story(insights, output_dir=session_dir / "output", voice_rate=voice_rate)

    logger.info("Pipeline complete for session %s", session_dir.name)
    return StoryResult(
        dataframe=df,
        profile=profile,
        column_types=column_types,
        chart_files=chart_files,
        insights=insights,
        narration=narration,
        session_dir=session_dir,
    )
