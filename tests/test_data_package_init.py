"""Smoke test that the public package API imports cleanly."""

from __future__ import annotations


def test_top_level_imports() -> None:
    import autonarrator
    from autonarrator.data import load_csv, profile_data
    from autonarrator.insights import generate_insights
    from autonarrator.narration import create_narrated_story
    from autonarrator.pipeline import run_pipeline
    from autonarrator.visualization import generate_charts

    assert autonarrator.__version__
    assert callable(load_csv)
    assert callable(profile_data)
    assert callable(generate_insights)
    assert callable(create_narrated_story)
    assert callable(generate_charts)
    assert callable(run_pipeline)
