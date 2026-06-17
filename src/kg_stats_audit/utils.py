"""Utility helpers for kg-stats-audit."""



def validate_column(df_columns: list, col: str, label: str) -> None:
    """Raise ValueError if *col* is not in *df_columns*."""
    if col not in df_columns:
        raise ValueError(
            f"{label} column '{col}' not found. Available columns: {list(df_columns)}"
        )
