from __future__ import annotations

import pandas as pd
import pytest

from autonarrator.data.profiler import detect_column_types, profile_data
from autonarrator.insights.engine import HeuristicInsightStrategy, OpenAIInsightStrategy, generate_insights
from autonarrator.insights.prompts import build_prompt


def test_heuristic_strategy_produces_nonempty_narrative(mixed_df: pd.DataFrame) -> None:
    profile = profile_data(mixed_df)
    types = detect_column_types(mixed_df)
    result = HeuristicInsightStrategy().generate(profile, types)
    assert isinstance(result, str)
    assert "Dataset Overview" in result
    assert "Data Health Score" in result


def test_generate_insights_without_api_key_uses_heuristic(mixed_df: pd.DataFrame) -> None:
    profile = profile_data(mixed_df)
    types = detect_column_types(mixed_df)
    result = generate_insights(profile, types, api_key=None)
    assert "Dataset Overview" in result


def test_build_prompt_includes_actual_column_names(mixed_df: pd.DataFrame) -> None:
    profile = profile_data(mixed_df)
    types = detect_column_types(mixed_df)
    prompt = build_prompt(profile, types)
    for col in mixed_df.columns:
        assert col in prompt
    # Regression: numeric/categorical counts must reflect real detected
    # columns, not always report zero (the original prompt-vocabulary bug).
    assert "**Numeric**: 0 columns" not in prompt
    assert "**Categorical**: 0 columns" not in prompt


def test_openai_strategy_falls_back_on_failure(
    mixed_df: pd.DataFrame, monkeypatch: pytest.MonkeyPatch
) -> None:
    import sys
    import types as pytypes

    profile = profile_data(mixed_df)
    column_types = detect_column_types(mixed_df)

    class ExplodingFallback:
        def generate(self, profile, column_types):  # noqa: ANN001
            return "fallback used"

    class _RaisingClient:
        def __init__(self, *args, **kwargs):  # noqa: ANN002, ANN003
            raise RuntimeError("simulated network failure")

    fake_openai_module = pytypes.SimpleNamespace(OpenAI=_RaisingClient)
    monkeypatch.setitem(sys.modules, "openai", fake_openai_module)

    strategy = OpenAIInsightStrategy(api_key="not-a-real-key", fallback=ExplodingFallback())
    # The (stubbed) OpenAI client raises internally; generate() must fall
    # back to the heuristic strategy rather than propagate the exception.
    result = strategy.generate(profile, column_types)
    assert result == "fallback used"
