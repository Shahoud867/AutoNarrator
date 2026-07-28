# Security Policy

## Supported Versions

AutoNarrator is a single-track project; only the latest release on `main` receives security fixes.

## Reporting a Vulnerability

Please **do not** open a public issue for security vulnerabilities. Instead, use GitHub's [private vulnerability reporting](https://github.com/Shahoud867/AutoNarrator/security/advisories/new) for this repository, or contact the maintainer directly via their [GitHub profile](https://github.com/Shahoud867).

Include, if possible:

- A description of the vulnerability and its potential impact
- Steps to reproduce (a minimal CSV/config that triggers it, if applicable)
- Any suggested mitigation

You should receive an initial response within a few days. Once a fix is available, a new release and a security advisory will be published.

## Known Security Considerations

This project is a data-analysis demo app, not a hardened multi-tenant service. If you deploy it publicly, be aware of the following:

- **OpenAI API keys** are entered per-session via the Streamlit UI (or `OPENAI_API_KEY`) and are never persisted to disk or logs, but Streamlit session state is held in server memory for the life of the session.
- **Upload limits** (`AUTONARRATOR_MAX_UPLOAD_MB`, `AUTONARRATOR_MAX_ROWS`) exist specifically to bound memory usage per request; do not disable them on a publicly reachable deployment.
- **Per-session output isolation**: each pipeline run writes to a UUID-scoped temp directory (see `autonarrator/pipeline.py`) to prevent concurrent users from overwriting each other's generated charts/audio.
- Uploaded CSV content is rendered back to the user (previews, charts) but is not executed; however, if you export data for use in spreadsheet software, be aware of standard CSV/formula-injection risks in that downstream tool.
