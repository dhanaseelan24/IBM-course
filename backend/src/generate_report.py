"""Programmatic generator for the Milestone 6 Netflix Data Analysis Report."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

import pandas as pd

DEFAULT_REPORT_PATH = Path(__file__).resolve().parents[2] / "report" / "Netflix_Data_Analysis_Report.md"


def _format_series_table(series: pd.Series, col1: str, col2: str = "Count") -> str:
    """Format a Pandas Series into a clean Markdown table."""
    if series.empty:
        return "_No valid records available._"
    lines = [f"| {col1} | {col2} |", "| :--- | ---: |"]
    for idx, val in series.items():
        lines.append(f"| {idx} | {int(val):,} |")
    return "\n".join(lines)


def generate_final_report(
    overview: dict[str, Any],
    cleaning_log: dict[str, Any],
    featured_df: pd.DataFrame,
    eda_results: dict[str, Any],
    viz_files: list[str],
    report_path: str | Path | None = None,
) -> str:
    """
    Generate report/Netflix_Data_Analysis_Report.md strictly from verified Python outputs.
    """
    target_path = Path(report_path) if report_path else DEFAULT_REPORT_PATH
    target_path.parent.mkdir(parents=True, exist_ok=True)

    kpis = eda_results["kpis"]
    dur_stats = eda_results["movie_duration_stats"]
    generated_date = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    raw_rows = overview["shape"]["rows"]
    raw_cols = overview["shape"]["columns"]
    cleaned_rows = cleaning_log["final_rows"]
    cleaned_cols = int(featured_df.shape[1])

    # Before-and-after missing value lookup
    before_map = {item["column"]: item for item in cleaning_log["missing_before"]}
    after_map = {item["column"]: item for item in cleaning_log["missing_after"]}

    missing_table_lines = [
        "| Column | Missing Before | % Before | Missing After | % After |",
        "| :--- | ---: | ---: | ---: | ---: |",
    ]
    for col in overview["columns"]:
        b = before_map.get(col, {"missing_count": 0, "missing_percentage": 0.0})
        a = after_map.get(col, {"missing_count": 0, "missing_percentage": 0.0})
        missing_table_lines.append(
            f"| `{col}` | {b['missing_count']:,} | {b['missing_percentage']}% | {a['missing_count']:,} | {a['missing_percentage']}% |"
        )

    # Column description table
    col_descriptions = {
        "show_id": "Unique identifier for each catalog title",
        "type": "Content format (`Movie` or `TV Show`)",
        "title": "Title name of the movie or series",
        "director": "Director(s) credited (`Unknown` if missing)",
        "cast": "Actors featured in the title (`Unknown` if missing)",
        "country": "Production country or countries (`Unknown` if missing)",
        "date_added": "Date the title was added to Netflix",
        "release_year": "Original theatrical or broadcast release year",
        "rating": "Audience maturity rating (e.g., `TV-MA`, `TV-14`, `PG-13`)",
        "duration": "Runtime in minutes (`Movie`) or seasons (`TV Show`)",
        "listed_in": "Comma-separated genre/category tags",
        "description": "Short synopsis of the title",
    }
    col_table_lines = [
        "| Column | Raw Dtype | Cleaned Dtype | Description |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for col in overview["columns"]:
        col_table_lines.append(
            f"| `{col}` | `{overview['dtypes'].get(col, 'object')}` | `{cleaning_log['verified_dtypes'].get(col, 'object')}` | {col_descriptions.get(col, 'Catalog metadata attribute')} |"
        )

    # Chart interpretation helper keyed by generated PNG filename
    top_country = kpis["top_country"]
    top_country_cnt = int(eda_results["top_10_countries"].iloc[0]) if not eda_results["top_10_countries"].empty else 0
    top_genre = kpis["top_genre"]
    top_genre_cnt = int(eda_results["top_10_genres"].iloc[0]) if not eda_results["top_10_genres"].empty else 0
    top_director = str(eda_results["top_10_directors"].index[0]) if not eda_results["top_10_directors"].empty else "N/A"
    top_director_cnt = int(eda_results["top_10_directors"].iloc[0]) if not eda_results["top_10_directors"].empty else 0
    top_rating = kpis["top_rating"]
    top_rating_cnt = int(eda_results["rating_counts"].iloc[0]) if not eda_results["rating_counts"].empty else 0
    peak_year = kpis["peak_addition_year"]
    peak_count = kpis["peak_addition_count"]
    peak_month = kpis["peak_addition_month"]

    chart_notes = {
        "01_rating_distribution_bar.png": (
            "Rating Distribution (Bar Chart)",
            f"Shows total title counts per maturity rating. `{top_rating}` leads the catalog with {top_rating_cnt:,} titles.",
        ),
        "02_content_type_pie.png": (
            "Movies vs TV Shows Share (Pie Chart)",
            f"Highlights the format split: Movies account for {kpis['movies_count']:,} titles ({kpis['movies_pct']}%) compared to {kpis['tv_shows_count']:,} TV Shows ({kpis['tv_shows_pct']}%).",
        ),
        "03_content_type_donut.png": (
            "Catalog Composition (Donut Chart)",
            f"Displays the {kpis['total_titles']:,}-title portfolio ratio between feature films and serialized television.",
        ),
        "04_yearly_additions_line.png": (
            "Yearly Content Additions (Line Chart)",
            f"Tracks annual additions across Movies, TV Shows, and Total catalog growth, peaking in {peak_year} with {peak_count:,} additions.",
        ),
        "05_top_10_countries_hbar.png": (
            "Top 10 Countries (Horizontal Bar Chart)",
            f"`{top_country}` leads global content production with {top_country_cnt:,} attributed titles across {kpis['unique_countries']:,} total represented countries.",
        ),
        "05b_top_10_genres_hbar.png": (
            "Top 10 Genres (Horizontal Bar Chart)",
            f"`{top_genre}` is the most frequent category tag ({top_genre_cnt:,} titles) across {kpis['unique_genres']:,} unique genre labels.",
        ),
        "05c_top_10_directors_hbar.png": (
            "Top 10 Directors (Horizontal Bar Chart)",
            f"Ranks the most prolific attributed directors; `{top_director}` leads with {top_director_cnt:,} titles.",
        ),
        "06_movie_duration_histogram.png": (
            "Movie Duration Distribution (Histogram)",
            f"Illustrates movie runtimes across {dur_stats['count']:,} films with a mean of {dur_stats['mean']} minutes and median of {dur_stats['median']} minutes (range {dur_stats['min']}–{dur_stats['max']} min).",
        ),
        "07_release_year_boxplot.png": (
            "Release Year by Content Type (Box Plot)",
            "Compares release-year spread and historical depth between Movies and TV Shows.",
        ),
        "08_cumulative_growth_area.png": (
            "Cumulative Catalog Growth (Area Chart)",
            "Visualizes cumulative library expansion over time stacked by Movies and TV Shows.",
        ),
        "09_monthly_yearly_heatmap.png": (
            "Monthly vs Yearly Additions (Heatmap)",
            f"Maps seasonal content drops across calendar months and years; `{peak_month}` recorded the highest monthly addition volume overall.",
        ),
        "10_rating_by_type_countplot.png": (
            "Content Ratings by Type (Count Plot)",
            "Contrasts maturity rating concentrations separately for Movies and TV Shows.",
        ),
        "11_top_countries_type_stacked_bar.png": (
            "Top 10 Countries Split by Type (Stacked Bar Chart)",
            "Reveals regional specialization between feature films and serialized TV Shows across the top 10 producing nations.",
        ),
    }

    viz_sections: list[str] = []
    for path_str in viz_files:
        fname = Path(path_str).name
        title, interp = chart_notes.get(fname, (fname, "Generated exploratory visualization."))
        viz_sections.append(
            f"### {title}\n\n![{title}](../backend/visualizations/{fname})\n\n- **Interpretation:** {interp}\n"
        )

    tv_seasons_series = eda_results["tv_season_counts"].rename(lambda x: f"{x} {'Season' if x == 1 else 'Seasons'}")

    report_sections = [
        "# Netflix Data Analysis — Final Project Report",
        "",
        "## Cover Page",
        "",
        "| Field | Details |",
        "| :--- | :--- |",
        "| **Project Title** | Netflix Content Catalog & Streaming Strategy Analysis |",
        "| **Dataset** | `netflix_movies.csv` |",
        "| **Business Domain** | Entertainment and Media (OTT Streaming Services) |",
        "| **Technology Stack** | Python, Pandas, NumPy, Matplotlib, Seaborn, HTML, CSS, JavaScript (Chart.js) |",
        f"| **Report Generated** | {generated_date} |",
        "",
        "---",
        "",
        "## 1. Executive Summary",
        "",
        f"This report presents an end-to-end analytical study of the Netflix catalog (`{cleaned_rows:,}` cleaned titles across `{cleaned_cols}` analytical attributes). "
        f"Movies represent **{kpis['movies_pct']}%** ({kpis['movies_count']:,} titles) of the catalog while TV Shows account for **{kpis['tv_shows_pct']}%** ({kpis['tv_shows_count']:,} titles). "
        f"Content spans **{kpis['unique_countries']:,}** countries and **{kpis['unique_genres']:,}** distinct genre tags, led by **{top_country}** ({top_country_cnt:,} titles) and **{top_genre}** ({top_genre_cnt:,} titles). "
        f"Catalog additions peaked in **{peak_year}** ({peak_count:,} additions), with **{top_rating}** as the single largest maturity rating ({top_rating_cnt:,} titles).",
        "",
        "## 2. Business Introduction",
        "",
        "Over-The-Top (OTT) streaming platforms compete on catalog breadth, regional relevance, and format balance. Evaluating catalog metadata systematically allows content acquisition, originals commissioning, and regional marketing teams to move beyond intuition and base programming decisions on verified historical patterns.",
        "",
        "## 3. Business Problems",
        "",
        "- **Format Balance:** Assessing the split between Movies (acquisition hooks) and TV Shows (long-term retention).",
        "- **Geographic Concentration:** Quantifying reliance on top content markets vs. international expansion hubs.",
        "- **Genre & Rating Mix:** Identifying dominant genres and maturity tiers across adult, teen, and family segments.",
        "- **Addition Cadence & Runtime Standards:** Understanding peak release years, monthly seasonality, movie runtimes, and series season depth.",
        "",
        "## 4. Business Requirements",
        "",
        "1. Reproducible Python ingestion, cleaning, and feature-engineering pipeline (`backend/src/`).",
        "2. Multi-dimensional exploratory analysis across 15 business dimensions (`eda.py`).",
        "3. High-resolution static reporting charts (`backend/visualizations/`) and clean CSV/JSON exports (`backend/output/`).",
        "4. Interactive web-based dashboard (`frontend/`) with dynamic cross-filtering and searchable Dataset Explorer.",
        "",
        "## 5. Project Objectives",
        "",
        "- Preserve raw data integrity while documenting every cleaning transformation.",
        "- Quantify catalog growth, regional output, genre prevalence, and talent concentration.",
        "- Deliver transparent, data-grounded insights without hardcoded metrics.",
        "",
        "## 6. Dataset Description & Dimensions",
        "",
        f"- **Raw CSV Dimensions:** `{raw_rows:,}` rows × `{raw_cols}` columns (`encoding={overview.get('structure', {}).get('encoding_detected', 'utf-8')}`)",
        f"- **Cleaned & Enriched Dimensions:** `{cleaned_rows:,}` rows × `{cleaned_cols}` columns",
        f"- **Release Year Span:** `{kpis['min_release_year']}` to `{kpis['max_release_year']}`",
        "",
        "## 7. Column Descriptions",
        "",
        "\n".join(col_table_lines),
        "",
        "## 8. Data Preprocessing, Missing Value & Duplicate Analysis",
        "",
        f"- **Exact Duplicate Rows Removed:** `{cleaning_log['exact_duplicates_removed']:,}`",
        f"- **Duplicate `show_id` Entries Removed:** `{cleaning_log['duplicate_show_ids_removed']:,}`",
        f"- **Shifted Durations Recovered from `rating`:** `{cleaning_log['shifted_duration_from_rating_fixed']:,}`",
        f"- **Invalid `release_year` Values Nulled:** `{cleaning_log['invalid_release_years_nulled']:,}`",
        f"- **Missing/Unparsed `date_added` Rows Preserved (`NaT`):** `{cleaning_log['date_added_missing_or_unparsed']:,}`",
        f"- **Imputed `'Unknown'` Counts:** `{cleaning_log['imputed_unknown_counts']}`",
        "",
        "### Before-and-After Missing Value Comparison",
        "",
        "\n".join(missing_table_lines),
        "",
        "## 9. Feature Engineering",
        "",
        "Valid-data-gated features created in `feature_engineering.py`:",
        "",
        f"- `content_year` & `content_month` / `content_month_name` (populated for `{int(featured_df['content_year'].notna().sum()):,}` rows with valid `date_added`)",
        f"- `duration_value` & `duration_unit` (populated for `{int(featured_df['duration_value'].notna().sum()):,}` rows with valid `duration`)",
        f"- `content_type` (`{int(featured_df['content_type'].notna().sum()):,}` valid rows)",
        f"- `primary_country` (`{int(featured_df['primary_country'].notna().sum()):,}` attributed rows) & `primary_genre` (`{int(featured_df['primary_genre'].notna().sum()):,}` attributed rows)",
        f"- `catalog_lag_years` (`{int(featured_df['catalog_lag_years'].notna().sum()):,}` rows) & `movie_duration_bucket` (`{int(featured_df['movie_duration_bucket'].notna().sum()):,}` movies)",
        "",
        "## 10. Exploratory Data Analysis (Numerical Results)",
        "",
        "### Movies vs TV Shows",
        _format_series_table(eda_results["type_distribution"], "Content Type"),
        "",
        "### Top 10 Content-Contributing Countries",
        _format_series_table(eda_results["top_10_countries"], "Country"),
        "",
        "### Top 10 Genres",
        _format_series_table(eda_results["top_10_genres"], "Genre"),
        "",
        "### Content Rating Distribution",
        _format_series_table(eda_results["rating_counts"], "Rating"),
        "",
        "### Top 10 Prolific Directors (Excluding Unknown)",
        _format_series_table(eda_results["top_10_directors"], "Director"),
        "",
        "### Top 15 Frequent Cast Members (Excluding Unknown)",
        _format_series_table(eda_results["top_15_actors"], "Actor"),
        "",
        "### Movie Duration Statistics",
        f"- **Count:** {dur_stats['count']:,} movies",
        f"- **Mean:** {dur_stats['mean']} minutes | **Median:** {dur_stats['median']} minutes | **Std Dev:** {dur_stats['std']} minutes",
        f"- **IQR:** {dur_stats['q25']} – {dur_stats['q75']} minutes (Min: {dur_stats['min']} min, Max: {dur_stats['max']} min)",
        "",
        "### TV Show Season Distribution",
        _format_series_table(tv_seasons_series.head(10), "Seasons"),
        "",
        "## 11. Data Visualization & Chart Interpretations",
        "",
        "\n".join(viz_sections),
        "## 12. Key Findings",
        "",
        f"1. **Movie-Heavy Catalog:** Movies comprise {kpis['movies_pct']}% of all titles vs. {kpis['tv_shows_pct']}% TV Shows.",
        f"2. **Geographic Concentration:** `{top_country}` leads with {top_country_cnt:,} titles across {kpis['unique_countries']:,} total countries represented.",
        f"3. **Dominant Category & Rating:** `{top_genre}` ({top_genre_cnt:,} titles) and `{top_rating}` ({top_rating_cnt:,} titles) anchor the library.",
        f"4. **Addition Peak & Seasonality:** Additions peaked in `{peak_year}` ({peak_count:,} titles), with `{peak_month}` leading monthly additions.",
        f"5. **Runtime & Series Longevity:** Movie runtimes average {dur_stats['mean']} minutes (median {dur_stats['median']} min), while {kpis['one_season_tv_pct']}% of TV Shows have 1 season.",
        "",
        "## 13. Business Insights",
        "",
        "- **Retention vs. Acquisition Mix:** While Movies drive breadth, a high share of single-season TV Shows creates renewal/binge-continuation opportunities.",
        "- **International Diversification:** Multi-country co-productions and strong non-US markets highlight the commercial importance of localized content.",
        "- **Mature Audience Skew:** High representation of mature/teen ratings (`TV-MA`, `TV-14`) signals strong adult positioning alongside room for family/kids differentiation.",
        "",
        "## 14. Recommendations",
        "",
        "1. **Invest in Multi-Season Series Retention:** Expand Season 2+ renewals for high-performing regional series to reduce subscriber churn.",
        "2. **Target Underrepresented Regional Genres:** Pair top international production hubs with underserved niche genres surfaced in cross-filtered dashboard views.",
        "3. **Optimize Release Calendar Around Seasonal Peaks:** Align flagship marketing campaigns with historical addition surges while testing counter-seasonal drops in quieter months.",
        "4. **Standardize Metadata Governance Upstream:** Enforce mandatory `country`, `director`, and `date_added` validation at ingestion to reduce `Unknown` attributions.",
        "",
        "## 15. Limitations",
        "",
        "- Dataset contains catalog metadata only; it lacks viewership hours, completion rates, subscriber churn, user ratings, and licensing cost figures.",
        "- Missing `director`, `cast`, and `country` attributions limit complete talent/origin coverage for unattributed entries.",
        "",
        "## 16. Conclusion",
        "",
        "This project delivers a reproducible Python analytics pipeline, publication-grade visualizations, and an interactive web dashboard grounded strictly in verified catalog metrics—equipping OTT stakeholders with self-service visibility across formats, geographies, genres, ratings, and release trends.",
        "",
        "## 17. Future Enhancements",
        "",
        "1. Integrate IMDb/TMDB audience ratings and box-office/popularity signals.",
        "2. Add an optional FastAPI or Flask REST API layer for larger multi-million-row streaming catalogs.",
        "3. Build NLP/TF-IDF content similarity recommendations using `description` and `listed_in`.",
    ]

    target_path.write_text("\n".join(report_sections), encoding="utf-8")
    return str(target_path)
