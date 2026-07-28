"""Insight generation strategies.

The original ``insight_generator.py`` had three overlapping functions
(``run_llm_local``, ``run_llm_direct``, ``run_llm_openai``) that duplicated
~200 lines of narrative-building logic; ``run_llm_local`` even re-derived
structured data by regex-parsing the *rendered prompt string* instead of
using the profile it was built from. This module replaces all three with a
single :class:`InsightStrategy` interface and two implementations, so prompt
or heuristic tweaks only need to happen in one place.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod

from autonarrator.config import settings
from autonarrator.data.profiler import ColumnType, DataProfile
from autonarrator.insights.prompts import SYSTEM_PROMPT, build_prompt

logger = logging.getLogger(__name__)


class InsightStrategy(ABC):
    """A pluggable way of turning a data profile into narrative insights."""

    @abstractmethod
    def generate(self, profile: DataProfile, column_types: dict[str, ColumnType]) -> str:
        raise NotImplementedError


class HeuristicInsightStrategy(InsightStrategy):
    """Rule-based insight generation requiring no external API.

    Used as the default (no API key supplied) and as the automatic fallback
    if the OpenAI call fails for any reason.
    """

    def generate(self, profile: DataProfile, column_types: dict[str, ColumnType]) -> str:
        rows, cols = profile.shape
        numeric_cols = [c for c, t in column_types.items() if t == ColumnType.NUMERIC]
        categorical_cols = [c for c, t in column_types.items() if t == ColumnType.CATEGORICAL]
        text_cols = [c for c, t in column_types.items() if t == ColumnType.TEXT]
        datetime_cols = [c for c, t in column_types.items() if t == ColumnType.DATETIME]
        missing_pct = profile.missing_percentage

        sections = [
            self._overview(rows, cols, numeric_cols, categorical_cols, text_cols),
            self._quality_assessment(missing_pct, profile),
            self._feature_engineering(numeric_cols, categorical_cols, datetime_cols),
            self._modeling_recommendation(numeric_cols, categorical_cols, datetime_cols, rows),
            self._action_plan(missing_pct, rows),
        ]
        return "\n\n".join(section for section in sections if section)

    @staticmethod
    def _overview(rows, cols, numeric_cols, categorical_cols, text_cols) -> str:
        if rows >= 10_000:
            scale, opportunity = "enterprise-scale", "comprehensive analytical powerhouse"
        elif rows >= 1_000:
            scale, opportunity = "substantial", "robust analytical foundation"
        elif rows >= 100:
            scale, opportunity = "well-sized", "solid analytical opportunity"
        else:
            scale, opportunity = "compact", "focused sample ideal for prototyping"

        diversity = (
            "excellent diversity for comprehensive modeling"
            if len(numeric_cols) + len(categorical_cols) >= 4
            else "sufficient variety for targeted analysis"
        )
        return (
            f"**Dataset Overview**: Your {scale} dataset contains {rows:,} records across "
            f"{cols} variables, creating a {opportunity}. With {len(numeric_cols)} numeric, "
            f"{len(categorical_cols)} categorical, and {len(text_cols)} text features, this "
            f"provides {diversity}."
        )

    @staticmethod
    def _quality_assessment(missing_pct: float, profile: DataProfile) -> str:
        if missing_pct < 1:
            score, desc = 9, "exceptional data hygiene with virtually no missing values"
        elif missing_pct < 5:
            score, desc = 8, "excellent data quality with minimal gaps"
        elif missing_pct < 15:
            score, desc = 6, "good foundation with manageable data gaps"
        else:
            score, desc = 4, "moderate quality requiring preprocessing attention"

        indicators = [desc]
        if profile.numeric_summary:
            indicators.append("strong quantitative foundation")
        if profile.categorical_summary:
            indicators.append("rich categorical diversity")

        return f"**Data Health Score: {score}/10** - {', '.join(indicators)}."

    @staticmethod
    def _feature_engineering(numeric_cols, categorical_cols, datetime_cols) -> str:
        suggestions = []
        if len(numeric_cols) > 1:
            suggestions.append("cross-feature ratios and polynomial interactions between numeric variables")
        if categorical_cols:
            suggestions.append("target/frequency encoding for categorical variables")
        if datetime_cols:
            suggestions.append(
                "temporal feature extraction (seasonality, cyclical patterns, time-since-event)"
            )
        if not suggestions:
            return ""
        return (
            f"**Feature Engineering Opportunities**: {'; '.join(suggestions)}. "
            "These transformations often unlock meaningful gains in downstream model performance."
        )

    @staticmethod
    def _modeling_recommendation(numeric_cols, categorical_cols, datetime_cols, rows) -> str:
        if len(numeric_cols) >= len(categorical_cols) and len(numeric_cols) > 2:
            model_rec = "gradient boosting (XGBoost/LightGBM) for numeric-pattern capture"
            validation = "time-series validation" if datetime_cols else "stratified k-fold cross-validation"
        elif categorical_cols:
            model_rec = "ensemble methods combining tree-based and linear models for mixed data types"
            validation = "stratified sampling to preserve categorical distribution"
        else:
            model_rec = "clustering (K-means, DBSCAN) for unsupervised pattern discovery"
            validation = "silhouette analysis and the elbow method for cluster validation"

        adequacy = (
            "excellent for statistical significance"
            if rows > 1000
            else "adequate for initial modeling"
            if rows > 100
            else "suitable for proof-of-concept development"
        )
        return (
            f"**Modeling Intelligence**: Data structure favors {model_rec}. "
            f"Sample size is {adequacy}. Recommended validation: {validation}."
        )

    @staticmethod
    def _action_plan(missing_pct: float, rows: int) -> str:
        urgency = "immediate" if missing_pct < 5 else "systematic"
        if rows < 500:
            timeline = "a few days"
        elif rows < 5000:
            timeline = "1-2 weeks"
        else:
            timeline = "2-4 weeks"
        return (
            f"**Action Plan**: Begin {urgency} exploratory analysis focusing on feature "
            f"correlations and target identification, then proceed to the feature engineering "
            f"and modeling steps above. Estimated timeline to first meaningful insights: {timeline}."
        )


class OpenAIInsightStrategy(InsightStrategy):
    """LLM-backed insight generation via the OpenAI API.

    Falls back to :class:`HeuristicInsightStrategy` on any API failure so a
    transient network/auth issue never breaks the user-facing flow.
    """

    def __init__(
        self, api_key: str, model: str | None = None, fallback: InsightStrategy | None = None
    ) -> None:
        self._api_key = api_key
        self._model = model or settings.openai_model
        self._fallback = fallback or HeuristicInsightStrategy()

    def generate(self, profile: DataProfile, column_types: dict[str, ColumnType]) -> str:
        prompt = build_prompt(profile, column_types)
        try:
            import openai

            client = openai.OpenAI(api_key=self._api_key)
            response = client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=settings.openai_max_tokens,
                temperature=0.3,
                top_p=0.9,
            )
            content = response.choices[0].message.content
            if not content:
                raise ValueError("OpenAI returned an empty response")
            return content
        except Exception as exc:
            # Log only the exception type, never its message/args: the
            # message could echo request content (including the prompt) and
            # must not end up in shared logs.
            logger.warning(
                "OpenAI insight generation failed (%s); using heuristic fallback.", type(exc).__name__
            )
            return self._fallback.generate(profile, column_types)


def generate_insights(
    profile: DataProfile,
    column_types: dict[str, ColumnType],
    api_key: str | None = None,
) -> str:
    """Generate insights using OpenAI if a key is supplied, otherwise heuristics."""
    strategy: InsightStrategy = OpenAIInsightStrategy(api_key) if api_key else HeuristicInsightStrategy()
    return strategy.generate(profile, column_types)
