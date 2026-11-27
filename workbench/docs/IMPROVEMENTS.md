# Changes and research

## Public repository check

Checked November 27, 2026. Sentinel's verified public source is [BashaarJavaid/MCP-Sentinel](https://github.com/BashaarJavaid/MCP-Sentinel), MIT licensed. The [Devpost description](https://devpost.com/software/sentinel-way5bd) establishes the original static-analysis, constrained-review, sandbox-probe workflow. The current repository has evolved beyond that submission; the extension uses its existing canonical reports and matcher.

## Implemented improvements

| Need | Added behavior | Validation |
| --- | --- | --- |
| A terminal report is hard to review repeatedly | Searchable local report interface with evidence and remediation | Frontend rendering/filter checks |
| Re-reviewing unchanged issues wastes effort | Baseline summary and new/matched filters using the existing matcher | Upstream matcher regressions plus workbench tests |
| A review checkbox could be mistaken for a security verdict | Local notes stored separately from immutable scanner findings | Note persistence and unchanged-status test |
| A failed scan could appear clean | Prior report remains visible and error/completion state stays explicit | Failure-retention and incomplete-report tests |
| Importing arbitrary JSON could produce misleading results | Native JSON schema and model invariants validate every import | Invalid schema/count/size tests |
| Reports need to travel into a developer workflow | Native JSON, validated SARIF, and Markdown downloads | HTTP exports and SARIF schema check |
| Demonstrating the app should avoid surprise costs | All browser-triggered scans use the explicit rules-only pipeline | Offline-tier argument regression and real fixture scan |

## Sensible next improvements

1. Validate usability with several maintainers and measure time to correctly prioritize a fixed finding set. No adoption or productivity gain has been measured yet.
2. Add codebase identity metadata to baseline selection. Current compatibility checks enforce scanner policy/tier rules, but users must choose comparable scans of the same logical repository. Similar target names do not prove identical provenance.
3. Add an explicit portable notes export with redaction preview. Notes currently remain private in SQLite and are not included in scanner exports.
4. Exercise optional Docker controls on a supported Docker host, using the upstream isolation contract and legitimate baselines. Static findings are not runtime confirmations.
5. Expand independent vulnerable/fixed fixtures based on measured detection gaps. More rule labels or a polished UI do not establish accuracy.

These are recommendations, not features claimed as shipped. The extension does not add AI discovery, automatic patching, runtime enforcement, remote repository execution, or broader language guarantees.
