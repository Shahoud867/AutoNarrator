from __future__ import annotations

import io
from pathlib import Path

from autonarrator.pipeline import run_pipeline


def test_run_pipeline_end_to_end(csv_bytes: io.BytesIO, tmp_path: Path) -> None:
    result = run_pipeline(csv_bytes, session_dir=tmp_path)

    assert result.dataframe.shape == (8, 5)
    assert result.profile.shape == (8, 5)
    assert result.chart_files, "expected at least one chart to be generated"
    assert all(Path(f).exists() for f in result.chart_files)
    assert "Dataset Overview" in result.insights
    assert result.narration.script_path.exists()
    assert result.session_dir == tmp_path


def test_run_pipeline_isolates_sessions(csv_bytes: io.BytesIO) -> None:
    csv_bytes.seek(0)
    result_a = run_pipeline(io.BytesIO(csv_bytes.getvalue()))
    result_b = run_pipeline(io.BytesIO(csv_bytes.getvalue()))
    assert result_a.session_dir != result_b.session_dir
