# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-07-28

### Added
- Restructured the project into an installable `autonarrator/` package (`data`, `visualization`, `insights`, `narration`, `ui`) with a Streamlit-free `pipeline.run_pipeline()` orchestration function.
- Full `pytest` suite (20 tests, 88% coverage) covering CSV loading/validation, profiling, the insight engine, narration, and the end-to-end pipeline.
- GitHub Actions CI (lint, type-check, tests on Python 3.10/3.11/3.12, Docker build) and Dependabot for pip/GitHub Actions/Docker.
- `Dockerfile` with the `espeak-ng` system dependency `pyttsx3` needs for narration on Linux hosts.
- `pyproject.toml`-based tooling: `ruff` (lint + format), `mypy`, `pre-commit` hooks.
- Environment-driven configuration (`autonarrator/config.py`, `.env.example`): upload limits, row limits, voice rate bounds, OpenAI model/token settings, output directory, log level.
- Per-session output isolation: each pipeline run writes to a unique temp directory instead of shared `output/`/`plots/` paths, preventing concurrent users from overwriting each other's files.
- CSV upload validation: size limit, row limit, empty-file/parse-error handling, with actionable error messages instead of raw exceptions.
- Structured `logging` throughout, replacing scattered `print()` debugging.
- LICENSE (MIT), CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md, issue templates, and a PR template.

### Changed
- Collapsed three overlapping insight-generation functions (`run_llm_local`, `run_llm_direct`, `run_llm_openai`) into a single `InsightStrategy` interface (`HeuristicInsightStrategy`, `OpenAIInsightStrategy`), removing ~200 lines of duplicated narrative-building logic.
- `app.py` is now a thin Streamlit view (`autonarrator/ui/app.py`) delegating all logic to `pipeline.run_pipeline`.
- Narration failures now report *why* text-to-speech is unavailable instead of silently degrading to text-only output.

### Fixed
- **Column-type vocabulary mismatch**: `detect_column_types` returned semantic labels (`"numeric"`, `"categorical"`, `"text"`) while the OpenAI prompt builder filtered on raw pandas dtype strings (`"int64"`, `"object"`, ...). The two vocabularies never matched, so the AI-generated insight path always reported zero numeric/categorical/datetime columns regardless of the actual dataset. Both now share a single `ColumnType` enum.
- Removed a committed Python virtual environment (`.venv/`, 35 files) from version control; `.gitignore` now correctly excludes it.

### Security
- Reduced the default CSV upload limit from 800MB (unbounded relative to server memory) to a configurable 50MB, mitigating a memory-exhaustion (DoS) vector on public deployments.
- Row-count limit added as a second guard rail independent of file size.

## [0.1.0] - Initial prototype

- Original single-commit prototype: CSV upload, profiling, chart generation, OpenAI/heuristic insights, and `pyttsx3` narration via a monolithic `app.py`.
