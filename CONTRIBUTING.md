# Contributing to AutoNarrator

Thanks for considering a contribution! This is a small project, so the process is intentionally lightweight.

## Development setup

```bash
git clone https://github.com/Shahoud867/AutoNarrator.git
cd AutoNarrator
python -m venv .venv
source .venv/bin/activate  # .venv\Scripts\activate on Windows
pip install -e ".[dev]"
pre-commit install
```

Run the app locally:

```bash
streamlit run app.py
```

## Before opening a PR

```bash
ruff check .            # lint
ruff format .           # format
mypy autonarrator       # type check
pytest                  # tests + coverage
```

All four must pass; CI enforces the same checks on every pull request.

## Project structure

```
autonarrator/
  data/           # CSV loading, validation, profiling
  visualization/  # chart generation
  insights/       # heuristic + OpenAI-backed insight strategies
  narration/      # script + text-to-speech
  ui/             # Streamlit presentation layer (thin; no business logic)
  pipeline.py     # pure orchestration function used by the UI (and testable without Streamlit)
tests/            # pytest suite, mirrors the package layout
```

Keep business logic out of `autonarrator/ui/` — it should only render widgets and call `pipeline.run_pipeline`. This separation is what makes the pipeline testable and reusable outside Streamlit.

## Commit style

Use short, descriptive commit messages, ideally in [Conventional Commits](https://www.conventionalcommits.org/) style (`fix:`, `feat:`, `docs:`, `refactor:`, `test:`, `chore:`). Keep commits scoped to one logical change.

## Reporting bugs / requesting features

Please use the issue templates under `.github/ISSUE_TEMPLATE/` — they capture the information needed to reproduce or evaluate a request.

## Code of Conduct

By participating, you agree to abide by the [Code of Conduct](CODE_OF_CONDUCT.md).
