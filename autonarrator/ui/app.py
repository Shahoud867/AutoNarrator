"""Streamlit UI: a thin view over :mod:`autonarrator.pipeline`.

The original ``app.py`` mixed UI, business logic, and file I/O in a single
90-line function, which made the pipeline untestable without a running
Streamlit server (see :mod:`autonarrator.pipeline`). This module only
renders widgets and delegates all real work to ``run_pipeline``.
"""

from __future__ import annotations

import logging

import pandas as pd
import streamlit as st

from autonarrator.config import settings
from autonarrator.data.loader import CsvValidationError
from autonarrator.logging_config import configure_logging
from autonarrator.pipeline import run_pipeline

configure_logging()
logger = logging.getLogger(__name__)

SAMPLE_DATA_PATH = "sample_data.csv"


def _render_sidebar() -> tuple[str | None, int]:
    st.sidebar.header("Configuration")
    api_key = st.sidebar.text_input(
        "OpenAI API Key (optional)",
        type="password",
        help="Not stored anywhere; used only for this session's request to OpenAI. "
        "Leave blank to use the built-in heuristic insight generator.",
    )
    voice_rate = st.sidebar.slider(
        "Narration Speed",
        settings.min_voice_rate,
        settings.max_voice_rate,
        settings.default_voice_rate,
    )
    return api_key or None, voice_rate


def _render_results(result) -> None:
    st.subheader("Data Visualizations")
    if result.chart_files:
        cols = st.columns(len(result.chart_files))
        for i, chart_file in enumerate(result.chart_files):
            with cols[i % len(cols)]:
                st.image(chart_file, use_container_width=True)
    else:
        st.info("No charts were generated for this dataset's column types.")

    st.subheader("AI-Generated Insights")
    st.markdown(result.insights)

    st.subheader("Narrated Story")
    if result.narration.has_audio:
        st.audio(str(result.narration.audio_path))
    else:
        st.info(
            "Voice narration isn't available in this environment "
            f"({result.narration.audio_error or 'unknown reason'}). "
            "The written script is below."
        )

    script_text = result.narration.script_path.read_text(encoding="utf-8")
    st.download_button(
        "Download Script",
        script_text,
        file_name="story_script.txt",
        mime="text/plain",
    )
    with st.expander("View script"):
        st.text_area("Generated script", script_text, height=200, label_visibility="collapsed")


def main() -> None:
    st.set_page_config(page_title="AutoNarrator", page_icon="📊", layout="wide")

    st.title("📊 AutoNarrator — Data Storytelling from CSV")
    st.markdown("*Transform your data into a compelling, narrated story in seconds.*")

    api_key, voice_rate = _render_sidebar()

    use_sample = st.checkbox("Use bundled sample dataset instead of uploading")
    uploaded_file = None
    if not use_sample:
        uploaded_file = st.file_uploader(
            f"Upload your CSV file (up to {settings.max_upload_mb}MB)", type=["csv"]
        )

    source = SAMPLE_DATA_PATH if use_sample else uploaded_file
    if source is None:
        return

    try:
        preview_df = pd.read_csv(source) if not use_sample else pd.read_csv(SAMPLE_DATA_PATH)
        if hasattr(source, "seek"):
            source.seek(0)
    except Exception as exc:
        st.error(f"Could not read file: {exc}")
        return

    st.success(f"Loaded dataset: {preview_df.shape[0]} rows, {preview_df.shape[1]} columns")
    with st.expander("Data Preview"):
        st.dataframe(preview_df.head())

    if not st.button("Generate Story", type="primary"):
        return

    with st.spinner("Analyzing data and generating your story..."):
        try:
            result = run_pipeline(source, api_key=api_key, voice_rate=voice_rate)
        except CsvValidationError as exc:
            st.error(str(exc))
            return
        except Exception:
            logger.exception("Pipeline failed unexpectedly")
            st.error("Something went wrong while generating your story. Please check the file and try again.")
            return

    _render_results(result)

    st.markdown("---")
    st.markdown(
        "Built by [Shahoud](https://github.com/Shahoud867) using Streamlit, pandas, and open-source AI tools."
    )


if __name__ == "__main__":
    main()
