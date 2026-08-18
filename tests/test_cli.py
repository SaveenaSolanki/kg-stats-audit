"""Tests for kg_stats_audit CLI."""

import re

from typer.testing import CliRunner

from kg_stats_audit.cli import app

runner = CliRunner()

ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")


def strip_ansi(text: str) -> str:
    """Remove ANSI color/format escape sequences from CLI output."""
    return ANSI_ESCAPE.sub("", text)


def test_help():
    """Verify --help prints usage and exits with 0."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage" in result.stdout


def test_audit_help():
    """Verify audit sub-command --help works."""
    result = runner.invoke(app, ["audit", "--help"])
    assert result.exit_code == 0
    assert "--nodes" in strip_ansi(result.stdout)


def test_audit_missing_files():
    """Should fail when required files do not exist."""
    result = runner.invoke(app, [
        "audit",
        "--nodes", "/nonexistent/nodes.csv",
        "--edges", "/nonexistent/edges.csv",
    ])
    assert result.exit_code != 0
