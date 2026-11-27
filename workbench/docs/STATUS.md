# Verification status

Base: upstream revision 03ebb7ecf897148fe6da90b37efc85af8920eeee.

- Real rules-only CLI run against the vulnerable public fixture: completed, execution successful, seven findings, no GPT review. The stored capture includes warnings; completion is limited to the chosen tier.
- Workbench tests cover strict imports, immutable scanner verdicts, persistent local notes, complete-only baselines, failure retention, offline pipeline selection, Markdown escaping, SARIF export, and loopback/origin restrictions.
- Browser visual QA and live audio/GUI interaction: unavailable because the browser access host is unavailable.
- Live GPT review and Docker probes: not run. Upstream retained metrics and captures are historical evidence, not new test results.
