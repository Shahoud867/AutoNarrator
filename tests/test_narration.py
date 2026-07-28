from __future__ import annotations

from pathlib import Path

from autonarrator.narration.tts import build_script, create_narrated_story


def test_build_script_wraps_insights() -> None:
    script = build_script("Some insight text.")
    assert "Some insight text." in script
    assert script.startswith("Welcome to your data story.")
    assert script.endswith("Thank you for using AutoNarrator.")


def test_create_narrated_story_always_writes_script(tmp_path: Path) -> None:
    result = create_narrated_story("Test insights", output_dir=tmp_path / "out")
    assert result.script_path.exists()
    assert "Test insights" in result.script_path.read_text(encoding="utf-8")
    # Audio may or may not be available depending on the host's TTS backend;
    # the script must always be produced regardless.
    if not result.has_audio:
        assert result.audio_error is not None
