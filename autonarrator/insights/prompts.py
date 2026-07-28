"""Prompt construction for the OpenAI insight strategy."""

from __future__ import annotations

import json

from autonarrator.data.profiler import ColumnType, DataProfile

SYSTEM_PROMPT = (
    "You are an expert data scientist and business intelligence consultant. "
    "Provide comprehensive, actionable insights that combine technical depth "
    "with business value. Your responses should be presentation-ready and "
    "inspire confidence in data-driven decision making."
)


def build_prompt(profile: DataProfile, column_types: dict[str, ColumnType]) -> str:
    """Build the LLM prompt describing the dataset for narrative generation."""
    total_rows, total_cols = profile.shape

    numeric_cols = [col for col, t in column_types.items() if t == ColumnType.NUMERIC]
    categorical_cols = [col for col, t in column_types.items() if t == ColumnType.CATEGORICAL]
    datetime_cols = [col for col, t in column_types.items() if t == ColumnType.DATETIME]

    return f"""
You are an expert data scientist and storyteller. Analyze this dataset comprehensively and craft an engaging, actionable narrative that guides the user through insights and next steps.

## DATASET PROFILE
**Shape**: {total_rows:,} rows x {total_cols} columns
**Columns**: {", ".join(profile.columns)}
**Missing Data**: {profile.missing_percentage:.1f}% overall

### Column Types & Distribution
- **Numeric**: {len(numeric_cols)} columns ({", ".join(numeric_cols) or "None"})
- **Categorical**: {len(categorical_cols)} columns ({", ".join(categorical_cols) or "None"})
- **DateTime**: {len(datetime_cols)} columns ({", ".join(datetime_cols) or "None"})

### Detailed Statistics
**Missing Values**: {json.dumps(profile.missing_values, indent=2)}
**Numeric Summary**: {json.dumps(profile.numeric_summary, indent=2, default=str)}
**Categorical Summary**: {json.dumps(profile.categorical_summary, indent=2, default=str)}

## YOUR MISSION
Create a comprehensive data story that covers:

### 1. EXECUTIVE SUMMARY & DATA STORY
Open with a compelling hook about what this dataset represents, its potential, and the most interesting pattern.

### 2. DATA QUALITY ASSESSMENT
Overall data health score (1-10) with reasoning, critical issues, and hidden quality gems.

### 3. FEATURE ENGINEERING GOLDMINE
Suggest specific derived features, transformations, interaction features, time-based features, text features, and categorical encodings based on the columns actually present.

### 4. DATA PREPROCESSING ROADMAP
Missing value strategy, outlier treatment, scaling/normalization, categorical preprocessing, and validation checks.

### 5. MACHINE LEARNING INTELLIGENCE
Likely problem type, 3-4 recommended models with reasoning, target variable insights, feature selection strategy, validation approach, and success metrics.

### 6. HIDDEN INSIGHTS & OPPORTUNITIES
Unexpected patterns, business questions this data could answer, and advanced analytics opportunities.

### 7. IMMEDIATE ACTION PLAN
Quick wins, medium-term goals, and a long-term vision, in priority order.

## OUTPUT REQUIREMENTS
Write in an engaging, confident tone that balances technical accuracy with accessibility. Use specific column names and values from the actual data. Provide concrete, actionable recommendations. Structure as a flowing narrative, not bullet points. Make it presentation-ready for stakeholders at any technical level.
"""
