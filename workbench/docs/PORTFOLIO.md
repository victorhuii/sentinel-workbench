# Sentinel Workbench

A local review workspace built on an existing open-source MCP security scanner.

![Sentinel Workbench cover](assets/cover.png)

**My contribution:** the browser report workbench, persistent review notes, baseline workflow, Markdown export, local HTTP boundaries, and associated regression tests. **Upstream contribution:** the scanner, detection rules, constrained model review, sandboxing, canonical schemas, SARIF writer, and baseline matcher. This project does not claim the original hackathon win.

[Repository](https://github.com/victorhuii/sentinel-workbench) · [Original project](https://github.com/BashaarJavaid/MCP-Sentinel) · [Changes and recommendations](IMPROVEMENTS.md)

## Project card

**Title:** Sentinel Workbench

**Description:** Review MCP security findings in a local browser workspace. Inspect evidence, compare compatible baselines, record private review notes, and export validated reports without triggering model calls or running target code.

**Stack:** Python · Sentinel · SQLite · JavaScript · SARIF

## Why this extension

The original scanner already performs substantial analysis. The useful addition was a quieter review workflow: separate new findings from known ones, read the evidence next to remediation, and keep human notes separate from machine verdicts.

A rules-only demo uses the real deliberately vulnerable upstream fixture. The captured report contains seven static candidates, all still needing review. This is an integration example, not a detection benchmark. The capture is saved in `workbench/examples/demo-report.json` with its warnings and coverage metadata.

![Real offline fixture scan: 0 Critical, 2 High, 3 Medium, 2 Low, 0 Informational findings](assets/fixture-scan.png)

These generated data graphics are not UI screenshots. PNG and SVG assets are in `workbench/docs/assets/`. Regenerate with `python3 workbench/make_assets.py` in an environment with Matplotlib installed.

## Demo

1. Run `.venv/bin/python -m workbench.app --demo` and open http://127.0.0.1:8771.
2. Read the completion state and confirm model review was not run.
3. Select a finding; show the source evidence, remediation, and scanner status.
4. Save a local review note. The scanner verdict remains unchanged.
5. Save the complete report as a baseline and rescan. Review matched/new state without hiding findings.
6. Export SARIF or Markdown. Open warnings and coverage before drawing conclusions.

## Validation limits

The new workbench and selected upstream baseline/finding/report/SARIF regressions were tested. The actual offline scanner was exercised on the public fixture. No paid model call or Docker run was performed. Browser access was unavailable; frontend checks use a minimal DOM harness. There are no verified browser screenshots in this kit.

## Resume copy

Extended an open-source MCP security scanner with a local review workbench, persistent notes, compatible-baseline comparison, and validated report exports. Preserved scanner verdicts and explicit incomplete-analysis states while adding focused Python and JavaScript regressions.

## License

MIT. Original scanner copyright: PortunusMCP Sentinel contributors. Original author: Malik Bashaar Javaid. Workbench extension: Victor Hui. Preserve these credits when presenting the project.
