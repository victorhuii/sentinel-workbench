# Verification status

Base: upstream revision 03ebb7ecf897148fe6da90b37efc85af8920eeee.

- Real rules-only CLI run against the vulnerable public fixture: completed, execution successful, seven findings, no GPT review. The stored capture includes warnings; completion is limited to the chosen tier.
- Workbench tests cover strict imports, immutable scanner verdicts, persistent local notes, complete-only baselines, failure retention, offline pipeline selection, Markdown escaping, SARIF export, and loopback/origin restrictions.
- Browser visual QA and live audio/GUI interaction: unavailable because the browser access host is unavailable.
- Live GPT review and Docker probes: not run. Upstream retained metrics and captures are historical evidence, not new test results.

- Selected Python regression suite: **41 passed**, including eight workbench tests and a real scanner integration regression.
- Frontend regression suite: **4 passed**; JavaScript syntax check passed.
- Full upstream suite was not rerun. New tests cover the extension and affected contracts; original detection metrics remain attributed historical results.

- Desktop launch and real background scan verified with the persistent supported Python runtime; owned test server stopped afterward.
- Desktop checkout is sparse to omit the upstream multi-gigabyte historical archive. Source, schemas, tests, docs, scripts, and workbench are present. Use `git sparse-checkout disable` to retrieve the complete archive if needed.
- Fork automation runs the focused workbench CI. The upstream full matrix and documentation deployment are retained as manual workflows to avoid unrelated heavyweight reruns and accidental Pages publication. The initial inherited Documentation run failed; it is not presented as a passing documentation deployment.
