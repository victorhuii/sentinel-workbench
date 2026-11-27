# Architecture

A local report, baseline and evidence-review workspace extending the MIT-licensed PortunusMCP Sentinel scanner.

## Data flow

```mermaid
flowchart TD
    n0["Supported upstream deterministic scan or report import"]
    n1["Canonical local report adapter"]
    n2["Baseline comparison and evidence view"]
    n3["SQLite private notes"]
    n4["Buildless local browser workspace"]
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
```

## Source map

- [workbench/app.py](../app.py)
- [workbench/web/app.js](../web/app.js)
- [workbench/tests/test_app.py](../tests/test_app.py)

## Evidence and boundaries

Contribution is the local workbench; original scanner ownership remains upstream. MIT fork by Malik Bashaar Javaid and contributors; profile documents only the local extension.

See [setup and recorded results](../../README.md), [design choices](DECISIONS.md), and [portfolio notes](PORTFOLIO.md).
