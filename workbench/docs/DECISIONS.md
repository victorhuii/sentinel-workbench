# Design choices

Sentinel Workbench — implementation rationale and tradeoffs.

| Choice | Why it fits this project | Cost or boundary |
| --- | --- | --- |
| Reuse the upstream scanner with explicit attribution | Keep original detection work and local review contribution distinguishable. | The fork does not claim the original scanner or hackathon award. |
| Offline rules-only demo and local review state | Provide an inspectable workflow without paid model calls or target execution. | Upstream GPT and Docker paths are separate and not validated by workbench checks. |
| Stable findings and private local notes | Support comparison and human review without changing scan evidence. | A completed scan is not proof that a server is safe. |

## Evidence and scope

Contribution is the local workbench; original scanner ownership remains upstream. MIT fork by Malik Bashaar Javaid and contributors; profile documents only the local extension.

Ownership: **Attributed fork extension**. Attribution and source notices remain in the [README](../../README.md).

See [architecture](ARCHITECTURE.md) and [portfolio notes](PORTFOLIO.md) for implementation details and existing evidence. This documentation update does not add a new benchmark or training run.
