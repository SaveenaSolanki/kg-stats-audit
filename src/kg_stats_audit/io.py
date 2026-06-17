"""I/O utilities for kg-stats-audit."""

from pathlib import Path

import pandas as pd


def read_csv_file(path: str, file_type: str = "file") -> pd.DataFrame:
    """Read a CSV file with validation.

    Args:
        path: Path to CSV.
        file_type: Description for error messages.

    Returns:
        DataFrame.

    Raises:
        FileNotFoundError: If file doesn't exist.
        ValueError: If file is empty.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{file_type} not found: {path}")
    df = pd.read_csv(path)
    if df.empty:
        raise ValueError(f"{file_type} is empty: {path}")
    return df


def write_csv(df: pd.DataFrame, path: str) -> None:
    """Write DataFrame to CSV."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)


def write_report(text: str, path: str) -> None:
    """Write text report to file."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text)
