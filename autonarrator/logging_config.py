"""Application-wide logging setup.

Replaces the scattered ``print()`` debugging that existed throughout the
original modules with a single configurable logger. Call
:func:`configure_logging` once at process start (the Streamlit entrypoint
does this); library modules just call ``logging.getLogger(__name__)``.
"""

from __future__ import annotations

import logging
import os


def configure_logging(level: str | None = None) -> None:
    """Configure root logging for the application.

    ``level`` defaults to the ``AUTONARRATOR_LOG_LEVEL`` environment
    variable, falling back to ``INFO``.
    """
    resolved_level = (level or os.environ.get("AUTONARRATOR_LOG_LEVEL", "INFO")).upper()
    logging.basicConfig(
        level=resolved_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )
