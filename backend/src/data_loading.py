"""Data loading and raw dataset inspection utilities for netflix_movies.csv."""

from __future__ import annotations

import csv
import io
import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

LOGGER = logging.getLogger(__name__)

EXPECTED_COLUMNS: list[str] = [
    "show_id",
    "type",
    "title",
    "director",
    "cast",
    "country",
    "date_added",
    "release_year",
    "rating",
    "duration",
    "listed_in",
    "description",
]

DEFAULT_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "netflix_movies.csv"


def verify_csv_structure(file_path: Path, encodings: tuple[str, ...] = ("utf-8-sig", "utf-8", "cp1252", "latin1")) -> dict[str, Any]:
    """Verify raw CSV header, encoding, and row column-count alignment before loading."""
    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at '{file_path}'. Please place netflix_movies.csv in backend/data/."
        )

    selected_encoding = None
    raw_text = None
    for enc in encodings:
        try:
            raw_text = file_path.read_text(encoding=enc)
            selected_encoding = enc
            break
        except UnicodeDecodeError:
            continue

    if raw_text is None or selected_encoding is None:
        raise UnicodeDecodeError("unknown", b"", 0, 1, f"Unable to decode {file_path} with encodings {encodings}.")

    reader = csv.reader(io.StringIO(raw_text))
    rows = list(reader)
    if not rows:
        raise ValueError(f"CSV file '{file_path}' is empty.")

    header = [col.strip() for col in rows[0]]
    data_rows = rows[1:]
    expected_len = len(header)
    malformed_rows = [
        {"row_number": idx + 2, "column_count": len(row)}
        for idx, row in enumerate(data_rows)
        if len(row) != expected_len
    ]

    missing_expected = [col for col in EXPECTED_COLUMNS if col not in header]
    extra_columns = [col for col in header if col not in EXPECTED_COLUMNS]

    return {
        "file_path": str(file_path),
        "encoding_detected": selected_encoding,
        "header": header,
        "raw_data_rows": len(data_rows),
        "missing_expected_columns": missing_expected,
        "extra_columns": extra_columns,
        "malformed_row_count": len(malformed_rows),
        "malformed_rows_sample": malformed_rows[:10],
    }


def load_dataset(file_path: str | Path | None = None, display_summary: bool = True) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load netflix_movies.csv into a Pandas DataFrame and return both DataFrame and inspection metadata."""
    target_path = Path(file_path) if file_path else DEFAULT_DATA_PATH
    structure_info = verify_csv_structure(target_path)

    df = pd.read_csv(
        target_path,
        encoding=structure_info["encoding_detected"],
        dtype=str,
        keep_default_na=True,
    )
    # Normalize header whitespace only; keep raw cell contents intact for cleaning log accuracy
    df.columns = [str(col).strip() for col in df.columns]

    # Convert release_year softly for initial inspection summary without mutating raw string columns unnecessarily
    summary = collect_dataset_overview(df, structure_info)
    if display_summary:
        print_dataset_overview(df, summary)

    return df, summary


def collect_dataset_overview(df: pd.DataFrame, structure_info: dict[str, Any] | None = None) -> dict[str, Any]:
    """Collect structural, statistical, duplicate, and data-quality profile metrics for Milestone 2 & 3.1."""
    buffer = io.StringIO()
    df.info(buf=buffer)
    info_text = buffer.getvalue()

    missing_counts = df.isna().sum().to_dict()
    total_rows = len(df)
    missing_pct = {
        col: round((count / total_rows) * 100, 2) if total_rows else 0.0
        for col, count in missing_counts.items()
    }

    duplicate_rows = int(df.duplicated().sum())
    duplicate_show_ids = int(df["show_id"].duplicated().sum()) if "show_id" in df.columns else 0

    whitespace_issues: dict[str, int] = {}
    for col in df.columns:
        series = df[col].dropna().astype(str)
        leading_trailing = int((series != series.str.strip()).sum())
        if leading_trailing > 0:
            whitespace_issues[col] = leading_trailing

    numeric_release = pd.to_numeric(df["release_year"], errors="coerce") if "release_year" in df.columns else pd.Series(dtype=float)

    return {
        "structure": structure_info or {},
        "shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "info_text": info_text,
        "head_5": df.head(5).to_dict(orient="records"),
        "tail_5": df.tail(5).to_dict(orient="records"),
        "describe_all": df.describe(include="all").replace({np.nan: None}).to_dict(),
        "release_year_numeric_summary": (
            numeric_release.describe().replace({np.nan: None}).to_dict() if not numeric_release.empty else {}
        ),
        "missing_counts": {k: int(v) for k, v in missing_counts.items()},
        "missing_percentages": missing_pct,
        "duplicate_full_rows": duplicate_rows,
        "duplicate_show_ids": duplicate_show_ids,
        "whitespace_issues": whitespace_issues,
    }


def print_dataset_overview(df: pd.DataFrame, summary: dict[str, Any]) -> None:
    """Print standard Milestone 3.1 inspection output to stdout."""
    print("=" * 72)
    print("3.1 DATA LOADING & DATASET OVERVIEW")
    print("=" * 72)
    print(f"Dataset Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"Column Names: {list(df.columns)}")
    print("\n--- First 5 Rows ---")
    print(df.head(5))
    print("\n--- Last 5 Rows ---")
    print(df.tail(5))
    print("\n--- Dataset Info ---")
    print(summary["info_text"])
    print("--- Statistical Summary (All Columns) ---")
    print(df.describe(include="all"))
    print("\n--- Missing Values ---")
    for col, count in summary["missing_counts"].items():
        print(f"  {col}: {count} ({summary['missing_percentages'][col]}%)")
    print(f"\nDuplicate Rows: {summary['duplicate_full_rows']}")
    print("=" * 72)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    load_dataset()
