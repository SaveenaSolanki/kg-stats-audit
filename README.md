<div align="center">

# 📊 kg-stats-audit

**Audit knowledge-graph structure with node/edge statistics.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-ac946f)](https://www.python.org/)
[![Tests](https://github.com/SaveenaSolanki/kg-stats-audit/actions/workflows/tests.yml/badge.svg)](https://github.com/SaveenaSolanki/kg-stats-audit/actions/workflows/tests.yml)
[![Last Commit](https://img.shields.io/github/last-commit/SaveenaSolanki/kg-stats-audit)](https://github.com/SaveenaSolanki/kg-stats-audit)
[![Repo Size](https://img.shields.io/github/repo-size/SaveenaSolanki/kg-stats-audit)](https://github.com/SaveenaSolanki/kg-stats-audit)
[![Part of CompBio Toolkit Suite](https://img.shields.io/badge/CompBio%20Toolkit%20Suite-Core%20Tool-ac946f)](https://github.com/SaveenaSolanki/compbio-toolkit-suite)

</div>

---

## Overview

`kg-stats-audit` reads a node CSV and an edge CSV and produces a comprehensive structural
audit: node-type counts, edge-relation counts, source-database breakdown,
signed-vs-unsigned edge analysis, degree distribution, and isolated-node detection —
everything you need to sanity-check a biomedical knowledge graph before modeling.

## Quick Start

```bash
# From source (recommended for now)
git clone https://github.com/SaveenaSolanki/kg-stats-audit.git
cd kg-stats-audit
pip install -e ".[dev]"

# Run with example data
kg-audit audit \
  --nodes examples/demo_nodes.csv \
  --edges examples/demo_edges.csv \
  --out examples/demo_report.md
```

Or use the bundled shell script:

```bash
bash examples/run_demo.sh
```

> PyPI release is planned. For now, install from source.

## CLI Reference

```
Usage: kg-audit audit [OPTIONS]

Options:
  -n, --nodes TEXT           Path to node CSV file.  [required]
  -e, --edges TEXT           Path to edge CSV file.  [required]
  --node-id-col TEXT         Column name for node ID  [default: node_id]
  --type-col TEXT            Column name for node type  [default: node_type]
  --source-col TEXT          Column for edge source  [default: source]
  --target-col TEXT          Column for edge target  [default: target]
  --relation-col TEXT        Column for edge relation  [default: relation]
  --db-col TEXT              Column for source database  [default: source_db]
  --sign-col TEXT            Column for edge sign  [default: sign]
  -o, --out TEXT             Markdown report output path
  --degrees-out TEXT         Degree CSV output path
  --types-out TEXT           Node-type counts CSV output path
  --relations-out TEXT       Edge-relation counts CSV output path
```

## Expected CSV Formats

### Nodes CSV

| Column       | Description                          |
|--------------|--------------------------------------|
| `node_id`    | Unique node identifier               |
| `node_type`  | Semantic type (protein, disease, …)  |
| `name`       | Human-readable label (optional)      |

### Edges CSV

| Column      | Description                               |
|-------------|-------------------------------------------|
| `source`    | Source node ID                            |
| `target`    | Target node ID                            |
| `relation`  | Relationship type (activates, inhibits, …)|
| `source_db` | Provenance database (Reactome, STRING, …) |
| `sign`      | Sign / polarity (activation, inhibition, …); may be empty |

All column names are configurable via CLI options.

## Requirements

- Python ≥ 3.10
- pandas ≥ 1.5.0
- typer ≥ 0.9.0
- rich ≥ 13.0.0

## Development

```bash
pytest
ruff check src/ tests/
```

## Data & Privacy

This tool operates on user-supplied knowledge-graph CSV files. It does **not** ship with,
download, or access any private or sensitive data. No telemetry is collected. All processing
happens locally.

## License

[MIT](LICENSE) — part of the [CompBio Toolkit Suite](https://github.com/SaveenaSolanki/compbio-toolkit-suite).
