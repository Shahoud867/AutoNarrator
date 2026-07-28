"""Script formatting and text-to-speech narration.

``pyttsx3`` depends on a platform audio backend (SAPI5 on Windows, NSSpeechSynthesizer
on macOS, espeak on Linux) that is frequently absent on headless/cloud hosts.
The original code swallowed that failure into a generic "audio unavailable"
message with no explanation. Here the failure reason is captured and
returned to the caller so the UI can tell the user *why* narration isn't
available instead of failing silently.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from autonarrator.config import settings

logger = logging.getLogger(__name__)


@dataclass
class NarrationResult:
    script_path: Path
    audio_path: Path | None
    audio_error: str | None = None

    @property
    def has_audio(self) -> bool:
        return self.audio_path is not None and self.audio_path.exists()


def build_script(insights: str) -> str:
    """Format insights into a narration script."""
    return (
        f"Welcome to your data story.\n\n{insights}\n\n"
        "This concludes your automated data analysis. Thank you for using AutoNarrator."
    ).strip()


def synthesize_speech(text: str, output_file: Path, voice_rate: int = 150, voice_id: int = 0) -> str | None:
    """Convert text to speech and save as a WAV file.

    Returns an error message on failure (instead of raising), since TTS
    unavailability is an expected, recoverable condition on many hosts.
    """
    try:
        import pyttsx3
    except ImportError as exc:
        return f"pyttsx3 is not installed: {exc}"

    try:
        engine = pyttsx3.init()
        voices = engine.getProperty("voices")
        if voices and len(voices) > voice_id:
            engine.setProperty("voice", voices[voice_id].id)

        rate = max(settings.min_voice_rate, min(settings.max_voice_rate, voice_rate))
        engine.setProperty("rate", rate)
        engine.setProperty("volume", 0.9)

        engine.save_to_file(text, str(output_file))
        engine.runAndWait()
    except Exception as exc:  # pyttsx3 raises backend-specific exceptions we can't enumerate.
        logger.warning("Text-to-speech synthesis failed: %s", exc)
        return str(exc)

    if not output_file.exists():
        return "Text-to-speech engine ran without producing an audio file (no audio backend available)."

    return None


def create_narrated_story(
    insights: str, output_dir: str | Path = "output", voice_rate: int = 150
) -> NarrationResult:
    """Create a narration script and (best-effort) audio narration."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    script = build_script(insights)
    script_path = output_dir / "story_script.txt"
    script_path.write_text(script, encoding="utf-8")

    audio_path = output_dir / "narration.wav"
    error = synthesize_speech(script, audio_path, voice_rate=voice_rate)

    return NarrationResult(
        script_path=script_path,
        audio_path=audio_path if error is None else None,
        audio_error=error,
    )
