"""Centralized, environment-driven configuration.

All tunables that were previously hardcoded (upload limits, default voice
rate, OpenAI model name, output directories) live here so they can be
overridden per-deployment via environment variables without touching code.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    """Application settings, overridable via environment variables."""

    # Upload limits. 800 MB with no guard rail allows a single request to
    # exhaust server memory; default to a much safer ceiling for a
    # Streamlit-hosted demo and let operators raise it deliberately.
    max_upload_mb: int = _env_int("AUTONARRATOR_MAX_UPLOAD_MB", 50)
    max_rows: int = _env_int("AUTONARRATOR_MAX_ROWS", 500_000)

    # Narration defaults.
    default_voice_rate: int = _env_int("AUTONARRATOR_DEFAULT_VOICE_RATE", 150)
    min_voice_rate: int = 100
    max_voice_rate: int = 300

    # OpenAI.
    openai_model: str = os.environ.get("AUTONARRATOR_OPENAI_MODEL", "gpt-4o-mini")
    openai_api_key: str | None = os.environ.get("OPENAI_API_KEY")
    openai_max_tokens: int = _env_int("AUTONARRATOR_OPENAI_MAX_TOKENS", 1500)

    # Output locations. A relative "output"/"plots" directory is fine for a
    # single local user, but collides across concurrent users of a hosted
    # deployment; pipeline callers should further scope this per session.
    output_root: str = os.environ.get("AUTONARRATOR_OUTPUT_DIR", "output")


settings = Settings()
