"""Tests for kg_stats_audit CLI."""

from typer.testing import CliRunner

from kg_stats_audit.cli import app

runner = CliRunner()


def test_help():
    """Verify --help prints usage and exits with 0."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage" in result.stdout


def test_audit_help():
    """Verify audit sub-command --help works."""
    result = runner.invoke(app, ["audit", "--help"])
    assert result.exit_code == 0
    assert "--nodes" in result.stdout


def test_audit_missing_files():
    """Should fail when required files do not exist."""
    result = runner.invoke(app, [
        "audit",
        "--nodes", "/nonexistent/nodes.csv",
        "--edges", "/nonexistent/edges.csv",
    ])
    assert result.exit_code != 0
