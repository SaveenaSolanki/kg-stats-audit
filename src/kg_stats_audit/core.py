"""Core KG audit logic: node/edge stats, degree, isolated nodes, sign analysis."""

from typing import Dict, List

import pandas as pd


def count_nodes_by_type(df: pd.DataFrame, type_col: str = "node_type") -> Dict[str, int]:
    """Count nodes by type.

    Returns dict: {type_name: count}.
    """
    if type_col not in df.columns:
        return {}
    counts = df[type_col].value_counts().to_dict()
    return {str(k): int(v) for k, v in counts.items()}


def count_edges_by_relation(df: pd.DataFrame, relation_col: str = "relation") -> Dict[str, int]:
    """Count edges by relation type.

    Returns dict: {relation: count}.
    """
    if relation_col not in df.columns:
        return {}
    counts = df[relation_col].value_counts().to_dict()
    return {str(k): int(v) for k, v in counts.items()}


def count_edges_by_source_db(df: pd.DataFrame, db_col: str = "source_db") -> Dict[str, int]:
    """Count edges by source database.

    Returns dict: {source_db: count}.
    """
    if db_col not in df.columns:
        return {}
    counts = df[db_col].dropna().value_counts().to_dict()
    return {str(k): int(v) for k, v in counts.items()}


def count_signed_vs_unsigned(df: pd.DataFrame, sign_col: str = "sign") -> Dict[str, int]:
    """Count signed vs unsigned edges.

    Returns dict with 'signed', 'unsigned', 'total' keys.
    """
    if sign_col not in df.columns:
        return {"signed": 0, "unsigned": len(df), "total": len(df)}

    signed = df[sign_col].notna() & (df[sign_col].astype(str).str.strip() != "")
    return {
        "signed": int(signed.sum()),
        "unsigned": int((~signed).sum()),
        "total": len(df),
    }


def compute_node_degrees(
    node_df: pd.DataFrame,
    edge_df: pd.DataFrame,
    node_id_col: str = "node_id",
    source_col: str = "source",
    target_col: str = "target",
) -> pd.DataFrame:
    """Compute degree for each node (in-degree + out-degree).

    Returns DataFrame with node_id, in_degree, out_degree, total_degree columns.
    """
    # Count out-degree
    out_degrees = edge_df[source_col].value_counts()

    # Count in-degree
    in_degrees = edge_df[target_col].value_counts()

    # Build result DataFrame
    result = node_df[[node_id_col]].copy()
    result["out_degree"] = result[node_id_col].map(out_degrees).fillna(0).astype(int)
    result["in_degree"] = result[node_id_col].map(in_degrees).fillna(0).astype(int)
    result["total_degree"] = result["out_degree"] + result["in_degree"]

    return result


def find_isolated_nodes(degree_df: pd.DataFrame, node_id_col: str = "node_id") -> List[str]:
    """Find nodes with zero total degree.

    Returns list of node IDs.
    """
    isolated = degree_df[degree_df["total_degree"] == 0]
    return isolated[node_id_col].tolist()


def generate_audit_report(
    node_df: pd.DataFrame,
    edge_df: pd.DataFrame,
    node_id_col: str = "node_id",
    type_col: str = "node_type",
    source_col: str = "source",
    target_col: str = "target",
    relation_col: str = "relation",
    db_col: str = "source_db",
    sign_col: str = "sign",
) -> str:
    """Generate a comprehensive markdown audit report.

    Returns markdown string.
    """
    lines = []
    lines.append("# Knowledge Graph Audit Report")
    lines.append("")
    lines.append("## Overview")
    lines.append("")
    lines.append(f"- **Total nodes**: {len(node_df)}")
    lines.append(f"- **Total edges**: {len(edge_df)}")
    lines.append("")

    # Node types
    node_types = count_nodes_by_type(node_df, type_col)
    if node_types:
        lines.append("## Node Types")
        lines.append("")
        lines.append("| Type | Count |")
        lines.append("|------|-------|")
        for ntype, count in sorted(node_types.items(), key=lambda x: -x[1]):
            lines.append(f"| {ntype} | {count} |")
        lines.append("")

    # Edge relations
    edge_rels = count_edges_by_relation(edge_df, relation_col)
    if edge_rels:
        lines.append("## Edge Relations")
        lines.append("")
        lines.append("| Relation | Count |")
        lines.append("|----------|-------|")
        for rel, count in sorted(edge_rels.items(), key=lambda x: -x[1]):
            lines.append(f"| {rel} | {count} |")
        lines.append("")

    # Source databases
    edge_dbs = count_edges_by_source_db(edge_df, db_col)
    if edge_dbs:
        lines.append("## Source Databases")
        lines.append("")
        lines.append("| Database | Count |")
        lines.append("|----------|-------|")
        for db, count in sorted(edge_dbs.items(), key=lambda x: -x[1]):
            lines.append(f"| {db} | {count} |")
        lines.append("")

    # Signed vs unsigned
    signed_stats = count_signed_vs_unsigned(edge_df, sign_col)
    lines.append("## Sign Coverage")
    lines.append("")
    lines.append(f"- **Signed edges**: {signed_stats['signed']}")
    lines.append(f"- **Unsigned edges**: {signed_stats['unsigned']}")
    sign_cov = (round(100 * signed_stats["signed"] / signed_stats["total"], 1)
                if signed_stats["total"] > 0 else 0)
    lines.append(f"- **Sign coverage**: {sign_cov}%")
    lines.append("")

    # Degree analysis
    degree_df = compute_node_degrees(
        node_df, edge_df, node_id_col, source_col, target_col
    )
    isolated = find_isolated_nodes(degree_df, node_id_col)

    lines.append("## Topology")
    lines.append("")
    lines.append(f"- **Mean degree**: {degree_df['total_degree'].mean():.2f}")
    lines.append(f"- **Median degree**: {degree_df['total_degree'].median():.1f}")
    lines.append(f"- **Max degree**: {degree_df['total_degree'].max()}")
    lines.append(f"- **Isolated nodes**: {len(isolated)}")
    if isolated:
        lines.append(
            f"- **Isolated node IDs**: {', '.join(isolated[:10])}"
            + (f"... (and {len(isolated) - 10} more)" if len(isolated) > 10 else "")
        )
    lines.append("")

    # Degree distribution
    deg_counts = degree_df["total_degree"].value_counts().sort_index()
    lines.append("## Degree Distribution")
    lines.append("")
    lines.append("| Degree | Count |")
    lines.append("|--------|-------|")
    for deg, count in deg_counts.items():
        lines.append(f"| {deg} | {count} |")
    lines.append("")

    return "\n".join(lines)
