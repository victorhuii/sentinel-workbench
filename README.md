# Sentinel Workbench

<!-- project-navigation:start -->
[Architecture](workbench/docs/ARCHITECTURE.md) · [Design choices](workbench/docs/DECISIONS.md) · [Portfolio](workbench/docs/PORTFOLIO.md) · [Demo and deployment](workbench/docs/DEPLOYMENT.md) · [Recorded demo](https://sentinel-workbench-3ey.pages.dev)
<!-- project-navigation:end -->

![Sentinel Workbench — generated result figure](workbench/docs/assets/fixture-scan.png)

*Generated result figure. Existing project evidence; this is not a browser screenshot.*

A local review interface for [PortunusMCP Sentinel](https://github.com/BashaarJavaid/MCP-Sentinel), the public MCP security scanner by Malik Bashaar Javaid and contributors.

This is an attributed extension of the MIT-licensed original, not the original hackathon submission. The scanner remains upstream code. The new contribution is the `workbench/` package: a small browser workspace for reports, baseline comparisons, evidence, and local review notes.

[Portfolio case study](workbench/docs/PORTFOLIO.md) · [Improvements and limits](workbench/docs/IMPROVEMENTS.md) · [Original scanner README](UPSTREAM_README.md)

## Start

The scanner supports **Python 3.10–3.13**, not Python 3.14. With Python 3.13:

```sh
python3.13 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/python -m workbench.app --demo
```

Or, with [uv](https://docs.astral.sh/uv/):

```sh
uv sync --python 3.13 --extra dev
uv run python -m workbench.app --demo
```

Open **http://127.0.0.1:8771**. The demo scans the deliberately vulnerable public fixture using real deterministic rules. It never runs the fixture server.

To scan your own local repository:

```sh
.venv/bin/python -m workbench.app --target /path/to/mcp-server
```

To inspect an existing native schema 1.7 report without scanning:

```sh
.venv/bin/python -m workbench.app --report /path/to/report.json
```

Use `--data /path/to/private-data` for a separate cache and notes database, or `--port 8772` for another port. Stop with Ctrl+C.

## What the workbench adds

- Search findings by rule, description, or file; filter by severity, baseline state, and local review state.
- Read exact evidence, remediation, OWASP classification, scanner verdict, warnings, and recorded coverage.
- Save reviewed/to-review notes locally without suppressing findings or changing scanner verdicts.
- Save only complete, execution-successful reports as baselines. Reuse Sentinel's existing matcher and compatibility checks.
- Export native JSON, schema-validated SARIF, and a concise Markdown review.
- Run scans in a background thread while prior results remain available. Errors and incomplete reports stay explicit.

All workbench-triggered scans force `rules_only=True` and pass no API key. They perform no model calls, Docker probes, or target execution. Importing a report may display historical review/runtime evidence recorded elsewhere; importing does not rerun those stages.

## Original capabilities retained

The upstream scanner includes Python and TypeScript static analysis, constrained model review, optional Docker-isolated probes, baselines, suppressions, and GitHub Actions/SARIF integration. See [the upstream instructions](UPSTREAM_README.md) for their requirements and documented limitations. Live model and Docker behavior were **not** exercised for this extension. Those optional commands can require credentials and incur costs; the workbench does not enable them.

Zero findings, a completed stage, or an OWASP mapping does not establish that a server is secure. Local “reviewed” means a note was recorded. A baseline finding no longer observed is not proof of a fix.

## Tests

```sh
.venv/bin/pytest workbench/tests/test_app.py tests/test_baseline.py tests/test_finding.py tests/test_report.py tests/test_sarif.py --no-cov -q
node --check workbench/web/app.js
node --test workbench/tests/frontend.test.cjs
```

The selected regression suite covers the new workbench and affected upstream report contracts. It is not a claim that the entire upstream suite or live services were retested. Frontend checks use a minimal DOM harness; browser visual QA was unavailable in this environment.

## Privacy and attribution

Reports and review notes stay under ignored `runtime/workbench/`. They may include source snippets: inspect exports before sharing. The server binds to loopback, validates Host and write origins, and serves fixed assets. It is a single-user local app, without internet-facing authentication.

Original repository: https://github.com/BashaarJavaid/MCP-Sentinel

Original submission: https://devpost.com/software/sentinel-way5bd

Base revision: `03ebb7ecf897148fe6da90b37efc85af8920eeee`. Original MIT copyright and notices are preserved. Victor Hui's extension is under the same MIT terms. Historical upstream artifacts and measurements are attributed to their original authors and have not been re-established by this extension.
