"""End-to-end backend orchestrator and CSV/JSON export utilities."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from data_cleaning import clean_dataset
from data_loading import DEFAULT_DATA_PATH, load_dataset
from eda import run_eda
from feature_engineering import engineer_features
from generate_report import DEFAULT_REPORT_PATH, generate_final_report
from visualization import DEFAULT_VIZ_DIR, generate_all_visualizations

LOGGER = logging.getLogger(__name__)

DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parents[1] / "output"
DEFAULT_DOC_PATH = Path(__file__).resolve().parents[2] / "documentation" / "Dataset_Analysis.md"


def _series_to_records(series: pd.Series, label_key: str = "label", value_key: str = "count") -> list[dict[str, Any]]:
    """Convert a Pandas value-counts Series to a JSON-safe list of dicts."""
    return [{label_key: str(idx), value_key: int(val)} for idx, val in series.items()]


def _build_histogram_bins(durations: pd.Series, bin_size: int = 15) -> list[dict[str, Any]]:
    """Pre-compute movie duration histogram bins for dashboard rendering."""
    if durations.empty:
        return []
    min_val = int((durations.min() // bin_size) * bin_size)
    max_val = int(((durations.max() // bin_size) + 1) * bin_size)
    bins = list(range(min_val, max_val + bin_size, bin_size))
    counts, edges = np.histogram(durations.to_numpy(), bins=bins)
    return [
        {"range": f"{int(edges[i])}-{int(edges[i + 1])}m", "min": int(edges[i]), "max": int(edges[i + 1]), "count": int(counts[i])}
        for i in range(len(counts))
    ]


def _serialize_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Export compact title-level records so the frontend supports interactive cross-filtering."""
    records: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        countries_raw = row.get("country", pd.NA)
        genres_raw = row.get("listed_in", pd.NA)
        countries_list = (
            [c.strip() for c in str(countries_raw).split(",") if c.strip() and c.strip().lower() != "unknown"]
            if pd.notna(countries_raw)
            else []
        )
        genres_list = (
            [g.strip() for g in str(genres_raw).split(",") if g.strip() and g.strip().lower() != "unknown"]
            if pd.notna(genres_raw)
            else []
        )
        records.append(
            {
                "show_id": None if pd.isna(row.get("show_id")) else str(row["show_id"]),
                "title": None if pd.isna(row.get("title")) else str(row["title"]),
                "type": None if pd.isna(row.get("content_type")) else str(row["content_type"]),
                "director": None if pd.isna(row.get("director")) else str(row["director"]),
                "primary_country": None if pd.isna(row.get("primary_country")) else str(row["primary_country"]),
                "countries": countries_list,
                "primary_genre": None if pd.isna(row.get("primary_genre")) else str(row["primary_genre"]),
                "genres": genres_list,
                "release_year": None if pd.isna(row.get("release_year")) else int(row["release_year"]),
                "content_year": None if pd.isna(row.get("content_year")) else int(row["content_year"]),
                "content_month": None if pd.isna(row.get("content_month")) else int(row["content_month"]),
                "rating": None if pd.isna(row.get("rating")) else str(row["rating"]),
                "duration": None if pd.isna(row.get("duration")) else str(row["duration"]),
                "duration_value": None if pd.isna(row.get("duration_value")) else int(row["duration_value"]),
                "duration_unit": None if pd.isna(row.get("duration_unit")) else str(row["duration_unit"]),
            }
        )
    return records


def build_dashboard_payload(
    df: pd.DataFrame,
    eda_results: dict[str, Any],
    cleaning_log: dict[str, Any],
) -> dict[str, Any]:
    """Assemble the full JSON contract consumed by the interactive web dashboard."""
    yearly_df = eda_results["yearly_additions_by_type"]
    yearly_records = [
        {
            "year": int(year),
            "Movie": int(row["Movie"]),
            "TV Show": int(row["TV Show"]),
            "Total": int(row["Total"]),
            "Cumulative": int(row["Cumulative"]),
        }
        for year, row in yearly_df.iterrows()
    ]

    countries_by_type_df = eda_results["top_10_countries_by_type"]
    countries_by_type = [
        {"country": str(country), "Movie": int(row["Movie"]), "TV Show": int(row["TV Show"]), "Total": int(row["Total"])}
        for country, row in countries_by_type_df.iterrows()
    ]

    tv_countries_df = eda_results["top_10_tv_countries"]
    tv_countries = [
        {"country": str(country), "TV Show": int(row["TV Show"]), "Movie": int(row["Movie"]), "Total": int(row["Total"])}
        for country, row in tv_countries_df.iterrows()
    ]

    genres_by_type_df = eda_results["top_10_genres_by_type"]
    genres_by_type = [
        {"genre": str(genre), "Movie": int(row["Movie"]), "TV Show": int(row["TV Show"]), "Total": int(row["Total"])}
        for genre, row in genres_by_type_df.iterrows()
    ]

    rating_by_type_df = eda_results["rating_by_type"]
    rating_by_type = [
        {"rating": str(rating), "Movie": int(row["Movie"]), "TV Show": int(row["TV Show"]), "Total": int(row["Total"])}
        for rating, row in rating_by_type_df.iterrows()
    ]

    heatmap_df = eda_results["year_month_heatmap"]
    heatmap_payload = {
        "months": list(heatmap_df.index.astype(str)),
        "years": [int(y) for y in heatmap_df.columns],
        "matrix": [[int(v) for v in row] for row in heatmap_df.to_numpy()],
    }

    records = _serialize_records(df)

    all_countries = sorted(eda_results["country_counts"].index.astype(str).tolist())
    all_genres = sorted(eda_results["genre_counts"].index.astype(str).tolist())
    all_ratings = sorted(df["rating"].dropna().astype(str).unique().tolist())
    all_years = sorted([int(y) for y in df["release_year"].dropna().unique().tolist()])
    all_added_years = sorted([int(y) for y in df["content_year"].dropna().unique().tolist()])

    return {
        "metadata": {
            "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "initial_rows": cleaning_log["initial_rows"],
            "cleaned_rows": cleaning_log["final_rows"],
            "duplicates_removed": cleaning_log["exact_duplicates_removed"] + cleaning_log["duplicate_show_ids_removed"],
        },
        "kpis": eda_results["kpis"],
        "aggregations": {
            "type_distribution": _series_to_records(eda_results["type_distribution"], "type", "count"),
            "yearly_additions": yearly_records,
            "monthly_additions": eda_results["monthly_additions"].to_dict(orient="records"),
            "year_month_heatmap": heatmap_payload,
            "top_10_countries": _series_to_records(eda_results["top_10_countries"], "country", "count"),
            "top_10_countries_by_type": countries_by_type,
            "top_10_tv_countries": tv_countries,
            "top_10_genres": _series_to_records(eda_results["top_10_genres"], "genre", "count"),
            "top_10_genres_by_type": genres_by_type,
            "top_category_combos": _series_to_records(eda_results["top_category_combos"], "category", "count"),
            "rating_distribution": _series_to_records(eda_results["rating_counts"], "rating", "count"),
            "rating_by_type": rating_by_type,
            "top_10_directors": _series_to_records(eda_results["top_10_directors"], "director", "count"),
            "top_15_actors": _series_to_records(eda_results["top_15_actors"], "actor", "count"),
            "movie_duration_stats": eda_results["movie_duration_stats"],
            "movie_duration_histogram": _build_histogram_bins(eda_results["movie_durations"]),
            "movie_duration_buckets": _series_to_records(eda_results["movie_duration_buckets"], "bucket", "count"),
            "tv_season_counts": [
                {"seasons": int(idx), "count": int(val)} for idx, val in eda_results["tv_season_counts"].items()
            ],
            "release_year_distribution": [
                {"year": int(y), "Movie": int(r["Movie"]), "TV Show": int(r["TV Show"]), "Total": int(r["Total"])}
                for y, r in eda_results["release_year_by_type"].iterrows()
            ],
        },
        "filter_options": {
            "types": ["Movie", "TV Show"],
            "countries": all_countries,
            "genres": all_genres,
            "ratings": all_ratings,
            "release_years": all_years,
            "content_years": all_added_years,
        },
        "records": records,
    }


def write_dataset_analysis_doc(overview: dict[str, Any], cleaning_log: dict[str, Any], doc_path: Path = DEFAULT_DOC_PATH) -> str:
    """Write Milestone 2 Dataset Analysis Document from verified raw CSV profiling."""
    doc_path.parent.mkdir(parents=True, exist_ok=True)
    structure = overview.get("structure", {})
    cols = overview["columns"]
    dtypes = overview["dtypes"]
    missing_counts = overview["missing_counts"]
    missing_pct = overview["missing_percentages"]

    numerical_cols = [c for c in cols if c in {"release_year"}]
    categorical_cols = [c for c in cols if c not in numerical_cols]

    lines = [
        "# Dataset Analysis Document (Milestone 2)",
        "",
        "## 1. Dataset Overview",
        f"- **Dataset Name:** `netflix_movies.csv`",
        f"- **Verified File Path:** `{structure.get('file_path', 'backend/data/netflix_movies.csv')}`",
        f"- **Encoding Detected:** `{structure.get('encoding_detected', 'utf-8')}`",
        f"- **Original Dataset Shape:** `{overview['shape']['rows']:,}` rows × `{overview['shape']['columns']}` columns",
        f"- **Malformed CSV Rows (column-count mismatch):** `{structure.get('malformed_row_count', 0)}`",
        f"- **Duplicate Full Rows:** `{overview['duplicate_full_rows']}`",
        f"- **Duplicate `show_id` Values:** `{overview['duplicate_show_ids']}`",
        "",
        "## 2. Column Inventory, Data Types & Missing Values",
        "",
        "| Column | Raw Dtype | Missing Count | Missing (%) | Role |",
        "| :--- | :--- | ---: | ---: | :--- |",
    ]
    for col in cols:
        role = "Numerical" if col in numerical_cols else "Categorical / Text"
        lines.append(f"| `{col}` | `{dtypes[col]}` | {missing_counts[col]:,} | {missing_pct[col]}% | {role} |")

    lines.extend(
        [
            "",
            "## 3. Categorical vs Numerical Columns",
            f"- **Numerical Columns (Raw / Parseable):** {', '.join(f'`{c}`' for c in numerical_cols) or 'None'} *(Note: `duration` is stored as mixed string e.g. `90 min` / `2 Seasons` and parsed into `duration_value` during cleaning.)*",
            f"- **Categorical & Text Columns:** {', '.join(f'`{c}`' for c in categorical_cols)}",
            "",
            "## 4. Inconsistent & Data-Quality Findings",
            f"- **Leading/Trailing Whitespace Columns:** {overview['whitespace_issues'] or 'None detected'}",
            f"- **Duration strings misplaced in `rating`:** `{cleaning_log['shifted_duration_from_rating_fixed']}`",
            f"- **Invalid/Unrecognized Ratings Mapped to `Not Rated`:** `{cleaning_log['invalid_ratings_flagged'] or 'None'}`",
            f"- **Invalid `release_year` Values:** `{cleaning_log['invalid_release_years_nulled']}`",
            f"- **Unparsed or Missing `date_added` Rows:** `{cleaning_log['date_added_missing_or_unparsed']}`",
            "",
            "## 5. Cleaning Decisions & Audit Summary",
            "- Preserved raw `backend/data/netflix_movies.csv` untouched.",
            f"- Imputed missing categorical attributions with `'Unknown'`: `{cleaning_log['imputed_unknown_counts']}`.",
            "- Parsed `date_added` to `datetime64[ns]` without deleting rows missing dates.",
            "- Split `duration` into numeric `duration_value` and standardized `duration_unit` (`min` vs `Seasons`), plus separate `movie_duration_min` and `tv_seasons`.",
        ]
    )
    doc_path.write_text("\n".join(lines), encoding="utf-8")
    return str(doc_path)


def run_full_pipeline(
    data_path: str | Path | None = None,
    output_dir: str | Path | None = None,
    viz_dir: str | Path | None = None,
    doc_path: str | Path | None = None,
    report_path: str | Path | None = None,
    display_summary: bool = True,
) -> dict[str, Any]:
    """Run Milestones 2, 3, and 6 end-to-end: Load -> Clean -> Feature Engineer -> EDA -> Visualize -> Export -> Report."""
    out_dir = Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    v_dir = Path(viz_dir) if viz_dir else DEFAULT_VIZ_DIR
    d_path = Path(doc_path) if doc_path else DEFAULT_DOC_PATH
    r_path = Path(report_path) if report_path else DEFAULT_REPORT_PATH

    raw_df, overview = load_dataset(data_path or DEFAULT_DATA_PATH, display_summary=display_summary)
    cleaned_df, cleaning_log = clean_dataset(raw_df)
    featured_df = engineer_features(cleaned_df)
    eda_results = run_eda(featured_df)

    viz_files = generate_all_visualizations(featured_df, eda_results, output_dir=v_dir)

    cleaned_csv_path = out_dir / "cleaned_netflix.csv"
    featured_df.to_csv(cleaned_csv_path, index=False, encoding="utf-8")

    dashboard_payload = build_dashboard_payload(featured_df, eda_results, cleaning_log)
    dashboard_json_path = out_dir / "dashboard_data.json"
    json_text = json.dumps(dashboard_payload, indent=2)
    dashboard_json_path.write_text(json_text, encoding="utf-8")

    # Also mirror to frontend/assets/dashboard_data.json when using default output path
    # so servers rooted at frontend/ (e.g., VS Code Live Server) can fetch it cleanly.
    if output_dir is None:
        frontend_assets_json = Path(__file__).resolve().parents[2] / "frontend" / "assets" / "dashboard_data.json"
        frontend_assets_json.parent.mkdir(parents=True, exist_ok=True)
        frontend_assets_json.write_text(json_text, encoding="utf-8")

    dataset_doc_path = write_dataset_analysis_doc(overview, cleaning_log, doc_path=d_path)
    final_report_path = generate_final_report(
        overview=overview,
        cleaning_log=cleaning_log,
        featured_df=featured_df,
        eda_results=eda_results,
        viz_files=viz_files,
        report_path=r_path,
    )

    return {
        "cleaned_csv": str(cleaned_csv_path),
        "dashboard_json": str(dashboard_json_path),
        "dataset_analysis_doc": dataset_doc_path,
        "final_report": final_report_path,
        "visualizations": viz_files,
        "kpis": eda_results["kpis"],
        "cleaning_log": cleaning_log,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Netflix Data Analysis backend pipeline.")
    parser.add_argument("--data", type=str, default=str(DEFAULT_DATA_PATH), help="Path to netflix_movies.csv")
    parser.add_argument("--output-dir", type=str, default=str(DEFAULT_OUTPUT_DIR), help="Directory for CSV/JSON outputs")
    parser.add_argument("--viz-dir", type=str, default=str(DEFAULT_VIZ_DIR), help="Directory for PNG visualizations")
    parser.add_argument("--quiet", action="store_true", help="Suppress detailed loading tables")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    results = run_full_pipeline(
        data_path=args.data,
        output_dir=args.output_dir,
        viz_dir=args.viz_dir,
        display_summary=not args.quiet,
    )
    print(f"\nPipeline complete! Generated {len(results['visualizations'])} charts.")
    print(f"Cleaned CSV: {results['cleaned_csv']}")
    print(f"Dashboard JSON: {results['dashboard_json']}")
    print(f"Dataset Analysis Doc: {results['dataset_analysis_doc']}")
    print(f"Final Report: {results['final_report']}")


if __name__ == "__main__":
    main()
