#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# demo: run kg-audit on the bundled example data
# ---------------------------------------------------------------------------
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "==> Installing kg-stats-audit (editable, with dev deps)..."
pip install -e "${PROJECT_DIR}[dev]"

echo ""
echo "==> Running audit on demo data..."
kg-audit audit \
  --nodes "${SCRIPT_DIR}/demo_nodes.csv" \
  --edges "${SCRIPT_DIR}/demo_edges.csv" \
  --out "${SCRIPT_DIR}/demo_report.md" \
  --degrees-out "${SCRIPT_DIR}/demo_degrees.csv" \
  --types-out "${SCRIPT_DIR}/demo_node_types.csv" \
  --relations-out "${SCRIPT_DIR}/demo_edge_relations.csv"

echo ""
echo "==> Audit complete. Outputs:"
ls -la "${SCRIPT_DIR}/demo_report.md" \
      "${SCRIPT_DIR}/demo_degrees.csv" \
      "${SCRIPT_DIR}/demo_node_types.csv" \
      "${SCRIPT_DIR}/demo_edge_relations.csv"

echo ""
echo "==> Running tests..."
pytest "${PROJECT_DIR}/tests/" -v
