# 📊 AutoNarrator

**Turn a CSV file into a narrated data story** — automatic profiling, charts, AI-written insights, and spoken narration, in one Streamlit app.

[![CI](https://github.com/Shahoud867/AutoNarrator/actions/workflows/ci.yml/badge.svg)](https://github.com/Shahoud867/AutoNarrator/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-261230.svg)](https://github.com/astral-sh/ruff)
[![Checked with mypy](https://img.shields.io/badge/mypy-checked-blue.svg)](https://mypy-lang.org/)

> 🔗 **Live demo:** deploy your own in minutes with the [Quick Start](#-quick-start) below, or see [Deployment](#-deployment) for one-click hosting on Streamlit Community Cloud.

---

## Why AutoNarrator?

Most "upload a CSV, get a dashboard" tools stop at charts. AutoNarrator goes one step further: it profiles your data, generates a written analytical narrative (via OpenAI or a built-in heuristic engine — no API key required), and reads that narrative aloud, producing a shareable audio + script pair suitable for a stakeholder update.

## ✨ Features

- **Automatic data profiling** — shape, dtypes, missing values, summary statistics
- **Smart visualizations** — distribution histograms, top-category bar charts, correlation heatmaps, chosen automatically based on column types
- **AI-generated insights** — OpenAI GPT by default when a key is provided, with a deterministic local fallback that requires no external API
- **Voice narration** — text-to-speech via `pyttsx3`, with a clear message (not a silent failure) if your host has no audio backend
- **Downloadable outputs** — narration script (`.txt`) and audio (`.wav`)
- **Configurable, safe upload limits** — guards against unbounded memory use on shared deployments

## 🏗️ Architecture

```mermaid
flowchart LR
    A[CSV Upload] --> B[data.loader<br/>validate + load]
    B --> C[data.profiler<br/>profile + type columns]
    C --> D[visualization.charts<br/>generate plots]
    C --> E[insights.engine<br/>heuristic or OpenAI]
    E --> F[narration.tts<br/>script + speech]
    D --> G[ui.app<br/>Streamlit view]
    F --> G
```

```
autonarrator/
├── data/            # CSV loading, validation, profiling (pure functions)
├── visualization/    # Chart generation (matplotlib/seaborn)
├── insights/         # HeuristicInsightStrategy + OpenAIInsightStrategy
├── narration/         # Script formatting + pyttsx3 text-to-speech
├── ui/                # Streamlit presentation layer only — no business logic
├── pipeline.py        # Pure orchestration: run_pipeline(csv) -> StoryResult
├── config.py          # Environment-driven settings
└── logging_config.py  # Centralized logging setup
```

`autonarrator/ui/` only renders widgets; every pipeline stage is a plain, testable Python function reachable through `pipeline.run_pipeline()` without a running Streamlit server. See [CONTRIBUTING.md](CONTRIBUTING.md) for the full layout rationale.

## 🚀 Quick Start

### Local (pip)

```bash
git clone https://github.com/Shahoud867/AutoNarrator.git
cd AutoNarrator
python -m venv .venv && source .venv/bin/activate   # .venv\Scripts\activate on Windows
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints (typically `http://localhost:8501`), upload a CSV (or check "Use bundled sample dataset"), and click **Generate Story**.

### Docker

```bash
docker build -t autonarrator .
docker run -p 8501:8501 autonarrator
```

The image bundles `espeak-ng`, the system TTS backend `pyttsx3` needs on Linux — voice narration works out of the box in the container, which is not guaranteed on managed Streamlit hosting (see [Deployment](#-deployment)).

## ⚙️ Configuration

All settings are environment variables (see [`.env.example`](.env.example)); copy it to `.env` and adjust as needed, or set them in your shell/host.

| Variable | Default | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | _(unset)_ | Enables AI-generated insights; falls back to the heuristic engine if unset or if the API call fails |
| `AUTONARRATOR_OPENAI_MODEL` | `gpt-4o-mini` | Chat model used for insight generation |
| `AUTONARRATOR_MAX_UPLOAD_MB` | `50` | Hard cap on uploaded file size |
| `AUTONARRATOR_MAX_ROWS` | `500000` | Hard cap on CSV row count |
| `AUTONARRATOR_DEFAULT_VOICE_RATE` | `150` | Default narration speed (100–300 wpm) |
| `AUTONARRATOR_OUTPUT_DIR` | `output` | Base directory for pipeline artifacts (each run gets its own subfolder) |
| `AUTONARRATOR_LOG_LEVEL` | `INFO` | Logging verbosity |

The OpenAI key can also be entered directly in the Streamlit sidebar per session — it is never written to disk or logged.

## 🌐 Deployment

### Streamlit Community Cloud
1. Push this repo to GitHub (public or accessible to Streamlit Cloud).
2. Go to [share.streamlit.io](https://share.streamlit.io), connect the repo, set the main file to `app.py`.
3. **Note:** Streamlit Cloud's containers do not include `espeak-ng`, so voice narration will report "not available" and fall back to text-only. Charts, insights, and script download all work normally.

### Docker (any host with audio backend support)
Use the included `Dockerfile` — see [Docker](#docker) above. This is the recommended path if audio narration matters for your deployment.

### Hugging Face Spaces
Create a new Space (Streamlit SDK), upload the repo contents, and set `app.py` as the entrypoint. Same TTS caveat as Streamlit Cloud applies unless you switch the Space to a custom Docker runtime using the provided `Dockerfile`.

## 🧪 Development

```bash
pip install -e ".[dev]"
pre-commit install

ruff check .            # lint
ruff format .           # format
mypy autonarrator       # type check
pytest                  # tests + coverage report
```

CI runs all four on every push/PR (`.github/workflows/ci.yml`), across Python 3.10–3.12, plus a Docker build check.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full contributor guide.

## 🗺️ Roadmap

Tracked as [GitHub Issues](https://github.com/Shahoud867/AutoNarrator/issues) — high-level direction:

- Custom voice profiles and multi-language narration
- Streaming insight generation (OpenAI streaming API)
- Video/slide-deck export of the generated story
- Real-time / streaming data source support

## 📄 License

[MIT](LICENSE) — see the license file for details.

## 🔒 Security

See [SECURITY.md](SECURITY.md) for the vulnerability reporting process and known deployment considerations.

## 🙌 Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Check [CHANGELOG.md](CHANGELOG.md) for recent history.

---

Built by [Shahoud](https://github.com/Shahoud867) using Streamlit, pandas, and open-source AI tools.
