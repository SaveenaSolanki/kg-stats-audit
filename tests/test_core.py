"""Tests for kg_stats_audit.core."""

import pandas as pd
import pytest

from kg_stats_audit.core import (
    count_nodes_by_type,
    count_edges_by_relation,
    count_edges_by_source_db,
    count_signed_vs_unsigned,
    compute_node_degrees,
    find_isolated_nodes,
    generate_audit_report,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def node_df() -> pd.DataFrame:
    return pd.DataFrame({
        "node_id": ["EGFR", "TP53", "BRAF", "TNF", "IL6", "AKT1",
                    "NSCLC", "BreastCA", "Inflammation", "MAPK_pathway", "PI3K_pathway"],
        "node_type": ["protein", "protein", "protein", "protein", "protein", "protein",
                      "disease", "disease", "process", "pathway", "pathway"],
        "name": [
            "Epidermal growth factor receptor",
            "Cellular tumor antigen p53",
            "Serine/threonine-protein kinase B-raf",
            "Tumor necrosis factor",
            "Interleukin-6",
            "RAC-alpha serine/threonine-protein kinase",
            "Non-small cell lung cancer",
            "Breast cancer",
            "Inflammatory response",
            "MAPK signaling pathway",
            "PI3K-Akt signaling pathway",
        ],
    })


@pytest.fixture
def edge_df() -> pd.DataFrame:
    return pd.DataFrame({
        "source": ["EGFR", "TNF", "TP53", "BRAF", "AKT1", "EGFR", "TP53",
                   "IL6", "TNF", "BRAF", "AKT1", "IL6"],
        "target": ["BRAF", "IL6", "AKT1", "MAPK_pathway", "PI3K_pathway",
                   "NSCLC", "BreastCA", "Inflammation", "Inflammation",
                   "NSCLC", "NSCLC", "NSCLC"],
        "relation": ["activates", "stimulates", "inhibits", "participates_in",
                     "participates_in", "implicated_in", "mutated_in",
                     "mediates", "mediates", "mutated_in", "implicated_in",
                     "associated_with"],
        "source_db": ["Reactome", "STRING", "Signor", "GO", "GO",
                      "DisGeNET", "DisGeNET", "Reactome", "Reactome",
                      "DisGeNET", "DisGeNET", "STRING"],
        "sign": ["activation", "activation", "inhibition", "", "",
                 "association", "association", "activation", "activation",
                 "association", "association", ""],
    })


# ---------------------------------------------------------------------------
# count_nodes_by_type
# ---------------------------------------------------------------------------

def test_count_nodes_by_type(node_df):
    result = count_nodes_by_type(node_df, "node_type")
    assert result == {
        "protein": 6,
        "disease": 2,
        "process": 1,
        "pathway": 2,
    }


def test_count_nodes_by_type_missing_column(node_df):
    result = count_nodes_by_type(node_df, "nonexistent")
    assert result == {}


def test_count_nodes_by_type_empty_df():
    df = pd.DataFrame({"node_type": []})
    result = count_nodes_by_type(df, "node_type")
    assert result == {}


# ---------------------------------------------------------------------------
# count_edges_by_relation
# ---------------------------------------------------------------------------

def test_count_edges_by_relation(edge_df):
    result = count_edges_by_relation(edge_df, "relation")
    assert result["activates"] == 1
    assert result["participates_in"] == 2
    assert result["implicated_in"] == 2
    assert result["mutated_in"] == 2
    assert result["stimulates"] == 1
    assert result["inhibits"] == 1
    assert result["mediates"] == 2
    assert result["associated_with"] == 1


def test_count_edges_by_relation_missing_col(edge_df):
    assert count_edges_by_relation(edge_df, "bogus") == {}


# ---------------------------------------------------------------------------
# count_edges_by_source_db
# ---------------------------------------------------------------------------

def test_count_edges_by_source_db(edge_df):
    result = count_edges_by_source_db(edge_df, "source_db")
    assert result == {
        "Reactome": 3,
        "STRING": 2,
        "Signor": 1,
        "GO": 2,
        "DisGeNET": 4,
    }


def test_count_edges_by_source_db_missing_col(edge_df):
    assert count_edges_by_source_db(edge_df, "nope") == {}


# ---------------------------------------------------------------------------
# count_signed_vs_unsigned
# ---------------------------------------------------------------------------

def test_count_signed_vs_unsigned(edge_df):
    result = count_signed_vs_unsigned(edge_df, "sign")
    assert result["total"] == 12
    # signed: rows where sign is non-empty
    assert result["signed"] == 9
    assert result["unsigned"] == 3


def test_count_signed_vs_unsigned_missing_col(edge_df):
    result = count_signed_vs_unsigned(edge_df, "missing")
    assert result == {"signed": 0, "unsigned": 12, "total": 12}


# ---------------------------------------------------------------------------
# compute_node_degrees
# ---------------------------------------------------------------------------

def test_compute_node_degrees(node_df, edge_df):
    result = compute_node_degrees(node_df, edge_df)
    assert list(result.columns) == ["node_id", "out_degree", "in_degree", "total_degree"]
    assert len(result) == len(node_df)

    # EGFR: source in 2 rows (EGFR->BRAF, EGFR->NSCLC), target in 0
    egfr = result[result["node_id"] == "EGFR"].iloc[0]
    assert egfr["out_degree"] == 2
    assert egfr["in_degree"] == 0
    assert egfr["total_degree"] == 2

    # NSCLC: out 0, in 5 (EGFR, BRAF, AKT1, IL6 -> NSCLC)
    nsclc = result[result["node_id"] == "NSCLC"].iloc[0]
    assert nsclc["out_degree"] == 0
    assert nsclc["in_degree"] == 4
    assert nsclc["total_degree"] == 4


def test_compute_node_degrees_empty_edges(node_df):
    empty_edge_df = pd.DataFrame(columns=["source", "target"])
    result = compute_node_degrees(node_df, empty_edge_df)
    assert (result["total_degree"] == 0).all()


# ---------------------------------------------------------------------------
# find_isolated_nodes
# ---------------------------------------------------------------------------

def test_find_isolated_nodes(node_df, edge_df):
    degree_df = compute_node_degrees(node_df, edge_df)
    isolated = find_isolated_nodes(degree_df)
    # PI3K_pathway: AKT1->PI3K_pathway, so PI3K_pathway has in_degree=1 -> not isolated
    # MAPK_pathway: BRAF->MAPK_pathway -> in_degree=1 -> not isolated
    # All other nodes appear in edge_df as source or target
    assert isolated == []


def test_find_isolated_nodes_with_isolated(node_df):
    # Make a tiny edge list that only uses a subset of nodes
    tiny_edges = pd.DataFrame({
        "source": ["EGFR"],
        "target": ["BRAF"],
    })
    degree_df = compute_node_degrees(node_df, tiny_edges)
    isolated = find_isolated_nodes(degree_df)
    assert "EGFR" not in isolated
    assert "BRAF" not in isolated
    assert "TP53" in isolated  # no edges touching TP53


# ---------------------------------------------------------------------------
# generate_audit_report
# ---------------------------------------------------------------------------

def test_generate_audit_report(node_df, edge_df):
    report = generate_audit_report(node_df, edge_df)
    assert isinstance(report, str)
    assert "Knowledge Graph Audit Report" in report
    assert "Total nodes" in report
    assert "Total edges" in report
    assert "protein" in report
    assert "isolated" in report.lower()


def test_generate_audit_report_empty():
    empty_nodes = pd.DataFrame({"node_id": [], "node_type": []})
    empty_edges = pd.DataFrame({"source": [], "target": [], "relation": [],
                                 "source_db": [], "sign": []})
    report = generate_audit_report(empty_nodes, empty_edges)
    assert "Total nodes" in report
    assert "Total edges" in report
