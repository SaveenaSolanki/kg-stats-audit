"""Typer CLI for kg-stats-audit. Entry-point script: kg-audit."""

from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from kg_stats_audit.core import (
    count_edges_by_relation,
    count_edges_by_source_db,
    count_nodes_by_type,
    count_signed_vs_unsigned,
    compute_node_degrees,
    find_isolated_nodes,
    generate_audit_report,
)
from kg_stats_audit.io import read_csv_file, write_csv, write_report

app = typer.Typer(
    help="Audit knowledge-graph structure with node/edge statistics.",
    no_args_is_help=True,
)
console = Console()


@app.callback()
def _callback() -> None:
    """kg-stats-audit — knowledge graph structure auditor."""


@app.command()
def audit(
    nodes: str = typer.Option(
        ..., "--nodes", "-n", help="Path to node CSV file."
    ),
    edges: str = typer.Option(
        ..., "--edges", "-e", help="Path to edge CSV file."
    ),
    node_id_col: str = typer.Option(
        "node_id", "--node-id-col", help="Column name for node ID in node CSV."
    ),
    type_col: str = typer.Option(
        "node_type", "--type-col", help="Column name for node type."
    ),
    source_col: str = typer.Option(
        "source", "--source-col", help="Column name for edge source node ID."
    ),
    target_col: str = typer.Option(
        "target", "--target-col", help="Column name for edge target node ID."
    ),
    relation_col: str = typer.Option(
        "relation", "--relation-col", help="Column name for edge relation type."
    ),
    db_col: str = typer.Option(
        "source_db", "--db-col", help="Column name for edge source database."
    ),
    sign_col: str = typer.Option(
        "sign", "--sign-col", help="Column name for edge sign."
    ),
    out: Optional[str] = typer.Option(
        None, "--out", "-o", help="Path for markdown audit report output."
    ),
    degrees_out: Optional[str] = typer.Option(
        None, "--degrees-out", help="Path for degree CSV output."
    ),
    types_out: Optional[str] = typer.Option(
        None, "--types-out", help="Path for node type counts CSV output."
    ),
    relations_out: Optional[str] = typer.Option(
        None, "--relations-out", help="Path for edge relation counts CSV output."
    ),
) -> None:
    """Run a knowledge-graph structure audit."""
    # ------------------------------------------------------------------
    # Load data
    # ------------------------------------------------------------------
    console.print("[bold cyan]Loading data...[/bold cyan]")
    node_df = read_csv_file(nodes, file_type="Node CSV")
    edge_df = read_csv_file(edges, file_type="Edge CSV")
    console.print(
        f"  Nodes: {len(node_df)}  |  Edges: {len(edge_df)}"
    )

    # ------------------------------------------------------------------
    # Node type counts
    # ------------------------------------------------------------------
    type_counts = count_nodes_by_type(node_df, type_col)
    if type_counts:
        table = Table(title="Node Types")
        table.add_column("Type", style="cyan")
        table.add_column("Count", justify="right")
        for ntype, count in sorted(type_counts.items(), key=lambda x: -x[1]):
            table.add_row(ntype, str(count))
        console.print(table)

    if types_out:
        import pandas as pd
        pd.DataFrame(
            list(type_counts.items()), columns=["node_type", "count"]
        ).to_csv(types_out, index=False)
        console.print(f"[green]Node type counts written to {types_out}[/green]")

    # ------------------------------------------------------------------
    # Edge relation counts
    # ------------------------------------------------------------------
    rel_counts = count_edges_by_relation(edge_df, relation_col)
    if rel_counts:
        table = Table(title="Edge Relations")
        table.add_column("Relation", style="cyan")
        table.add_column("Count", justify="right")
        for rel, count in sorted(rel_counts.items(), key=lambda x: -x[1]):
            table.add_row(rel, str(count))
        console.print(table)

    if relations_out:
        import pandas as pd
        pd.DataFrame(
            list(rel_counts.items()), columns=["relation", "count"]
        ).to_csv(relations_out, index=False)
        console.print(f"[green]Edge relation counts written to {relations_out}[/green]")

    # ------------------------------------------------------------------
    # Source database counts
    # ------------------------------------------------------------------
    db_counts = count_edges_by_source_db(edge_df, db_col)
    if db_counts:
        table = Table(title="Source Databases")
        table.add_column("Database", style="cyan")
        table.add_column("Count", justify="right")
        for db, count in sorted(db_counts.items(), key=lambda x: -x[1]):
            table.add_row(db, str(count))
        console.print(table)

    # ------------------------------------------------------------------
    # Sign coverage
    # ------------------------------------------------------------------
    sign_stats = count_signed_vs_unsigned(edge_df, sign_col)
    cov = (
        round(100 * sign_stats["signed"] / sign_stats["total"], 1)
        if sign_stats["total"] > 0
        else 0
    )
    console.print(f"[bold]Sign coverage:[/bold] {sign_stats['signed']} signed / "
                  f"{sign_stats['unsigned']} unsigned ({cov}%)")

    # ------------------------------------------------------------------
    # Degree analysis
    # ------------------------------------------------------------------
    degree_df = compute_node_degrees(
        node_df, edge_df, node_id_col, source_col, target_col
    )
    isolated = find_isolated_nodes(degree_df, node_id_col)

    console.print(
        f"[bold]Topology:[/bold] mean degree={degree_df['total_degree'].mean():.2f}  "
        f"median={degree_df['total_degree'].median():.1f}  "
        f"max={degree_df['total_degree'].max()}  "
        f"isolated={len(isolated)}"
    )

    if degrees_out:
        write_csv(degree_df, degrees_out)
        console.print(f"[green]Degree data written to {degrees_out}[/green]")

    # ------------------------------------------------------------------
    # Generate and optionally write full audit report
    # ------------------------------------------------------------------
    report = generate_audit_report(
        node_df=node_df,
        edge_df=edge_df,
        node_id_col=node_id_col,
        type_col=type_col,
        source_col=source_col,
        target_col=target_col,
        relation_col=relation_col,
        db_col=db_col,
        sign_col=sign_col,
    )

    if out:
        write_report(report, out)
        console.print(f"[green]Audit report written to {out}[/green]")
    else:
        # Print a condensed version to console
        console.print("\n[bold]Audit complete.[/bold] Use --out to write the full report.")
