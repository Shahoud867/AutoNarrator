"""Chart generation based on detected column types."""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Must be set before importing pyplot; safe for headless servers.
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

logger = logging.getLogger(__name__)

MAX_SUBPLOTS = 4

try:
    plt.style.use("seaborn-v0_8")
except OSError:
    plt.style.use("default")
sns.set_palette("husl")


def _new_grid(n: int) -> tuple[plt.Figure, list[plt.Axes]]:
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()
    for j in range(n, len(axes)):
        axes[j].axis("off")
    return fig, axes


def generate_charts(df: pd.DataFrame, output_dir: str | Path = "plots") -> list[str]:
    """Generate distribution, top-category, and correlation charts.

    Returns the list of file paths written, skipping any chart type that
    doesn't apply to the given data (e.g. no correlation heatmap for a
    single numeric column).
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    chart_files: list[str] = []

    numeric_cols = df.select_dtypes(include=["number"]).columns
    categorical_cols = df.select_dtypes(include=["object"]).columns

    if len(numeric_cols) > 0:
        cols_to_plot = numeric_cols[:MAX_SUBPLOTS]
        fig, axes = _new_grid(len(cols_to_plot))
        for i, col in enumerate(cols_to_plot):
            df[col].hist(bins=20, ax=axes[i], alpha=0.7)
            axes[i].set_title(f"{col} Distribution")
            axes[i].set_xlabel(col)
            axes[i].set_ylabel("Frequency")
        plt.tight_layout()
        hist_file = output_dir / "numeric_distributions.png"
        fig.savefig(hist_file, dpi=150, bbox_inches="tight")
        plt.close(fig)
        chart_files.append(str(hist_file))

    if len(categorical_cols) > 0:
        cols_to_plot = categorical_cols[:MAX_SUBPLOTS]
        fig, axes = _new_grid(len(cols_to_plot))
        for i, col in enumerate(cols_to_plot):
            df[col].value_counts().head(10).plot(kind="bar", ax=axes[i])
            axes[i].set_title(f"{col} Top Values")
            axes[i].tick_params(axis="x", rotation=45)
        plt.tight_layout()
        bar_file = output_dir / "categorical_distributions.png"
        fig.savefig(bar_file, dpi=150, bbox_inches="tight")
        plt.close(fig)
        chart_files.append(str(bar_file))

    if len(numeric_cols) > 1:
        fig = plt.figure(figsize=(10, 8))
        correlation_matrix = df[numeric_cols].corr()
        sns.heatmap(correlation_matrix, annot=True, cmap="coolwarm", center=0)
        plt.title("Correlation Matrix")
        corr_file = output_dir / "correlation_matrix.png"
        fig.savefig(corr_file, dpi=150, bbox_inches="tight")
        plt.close(fig)
        chart_files.append(str(corr_file))

    logger.info("Generated %d chart(s) in %s", len(chart_files), output_dir)
    return chart_files
