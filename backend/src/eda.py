"""Exploratory Data Analysis (EDA) module for Netflix catalog insights."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from feature_engineering import MONTH_NAMES


def _explode_multi_value(df: pd.DataFrame, column: str, ignore_values: set[str] | None = None) -> pd.Series:
    """Split comma-separated column values into a clean 1D Series of non-empty tokens."""
    if column not in df.columns:
        return pd.Series(dtype="string")

    ignore_lower = {v.lower() for v in (ignore_values or set())}
    series = df[column].dropna().astype(str).str.split(",").explode().str.strip()
    series = series[series != ""]
    if ignore_lower:
        series = series[~series.str.lower().isin(ignore_lower)]
    return series


def _explode_with_type(df: pd.DataFrame, column: str, ignore_values: set[str] | None = None) -> pd.DataFrame:
    """Explode a comma-separated column alongside content_type for cross-tabulations."""
    if column not in df.columns or "content_type" not in df.columns:
        return pd.DataFrame(columns=[column, "content_type"])

    ignore_lower = {v.lower() for v in (ignore_values or set())}
    sub = df[[column, "content_type"]].dropna(subset=[column, "content_type"]).copy()
    sub[column] = sub[column].astype(str).str.split(",")
    exploded = sub.explode(column)
    exploded[column] = exploded[column].astype(str).str.strip()
    exploded = exploded[exploded[column] != ""]
    if ignore_lower:
        exploded = exploded[~exploded[column].str.lower().isin(ignore_lower)]
    return exploded


def run_eda(df: pd.DataFrame) -> dict[str, Any]:
    """Execute full Exploratory Data Analysis across all 15 Milestone 3.4 dimensions."""
    total_titles = int(len(df))
    type_counts = df["content_type"].value_counts(dropna=True)
    movies_count = int(type_counts.get("Movie", 0))
    tv_shows_count = int(type_counts.get("TV Show", 0))

    movies_pct = round((movies_count / total_titles) * 100, 2) if total_titles else 0.0
    tv_pct = round((tv_shows_count / total_titles) * 100, 2) if total_titles else 0.0

    # Country-wise & Top 10 countries
    countries_series = _explode_multi_value(df, "country", {"unknown"})
    country_counts = countries_series.value_counts()
    top_10_countries = country_counts.head(10)

    countries_by_type_df = _explode_with_type(df, "country", {"unknown"})
    country_type_pivot = (
        pd.crosstab(countries_by_type_df["country"], countries_by_type_df["content_type"])
        if not countries_by_type_df.empty
        else pd.DataFrame(columns=["Movie", "TV Show"])
    )
    for col in ("Movie", "TV Show"):
        if col not in country_type_pivot.columns:
            country_type_pivot[col] = 0
    country_type_pivot["Total"] = country_type_pivot["Movie"] + country_type_pivot["TV Show"]
    top_10_countries_by_type = country_type_pivot.sort_values("Total", ascending=False).head(10)
    top_10_tv_countries = country_type_pivot.sort_values("TV Show", ascending=False).head(10)

    # Genre-wise & Top 10 genres
    genres_series = _explode_multi_value(df, "listed_in", {"unknown"})
    genre_counts = genres_series.value_counts()
    top_10_genres = genre_counts.head(10)

    genres_by_type_df = _explode_with_type(df, "listed_in", {"unknown"})
    genre_type_pivot = (
        pd.crosstab(genres_by_type_df["listed_in"], genres_by_type_df["content_type"])
        if not genres_by_type_df.empty
        else pd.DataFrame(columns=["Movie", "TV Show"])
    )
    for col in ("Movie", "TV Show"):
        if col not in genre_type_pivot.columns:
            genre_type_pivot[col] = 0
    genre_type_pivot["Total"] = genre_type_pivot["Movie"] + genre_type_pivot["TV Show"]
    top_10_genres_by_type = genre_type_pivot.sort_values("Total", ascending=False).head(10)

    top_category_combos = df["listed_in"].dropna().value_counts().head(10)

    # Rating-wise
    rating_counts = df["rating"].value_counts(dropna=True)
    rating_by_type = pd.crosstab(df["rating"], df["content_type"])
    for col in ("Movie", "TV Show"):
        if col not in rating_by_type.columns:
            rating_by_type[col] = 0
    rating_by_type["Total"] = rating_by_type["Movie"] + rating_by_type["TV Show"]
    rating_by_type = rating_by_type.sort_values("Total", ascending=False)

    # Directors & Cast
    directors_series = _explode_multi_value(df, "director", {"unknown"})
    director_counts = directors_series.value_counts()
    top_10_directors = director_counts.head(10)

    cast_series = _explode_multi_value(df, "cast", {"unknown"})
    cast_counts = cast_series.value_counts()
    top_15_actors = cast_counts.head(15)

    # Year-wise release year distribution
    release_year_counts = df["release_year"].dropna().astype(int).value_counts().sort_index()
    release_year_by_type = pd.crosstab(df["release_year"].dropna().astype(int), df.loc[df["release_year"].notna(), "content_type"])
    for col in ("Movie", "TV Show"):
        if col not in release_year_by_type.columns:
            release_year_by_type[col] = 0
    release_year_by_type["Total"] = release_year_by_type["Movie"] + release_year_by_type["TV Show"]

    # Yearly content additions (content_year)
    valid_added = df.dropna(subset=["content_year"]).copy()
    valid_added["content_year_int"] = valid_added["content_year"].astype(int)
    yearly_additions_by_type = pd.crosstab(valid_added["content_year_int"], valid_added["content_type"]).sort_index()
    for col in ("Movie", "TV Show"):
        if col not in yearly_additions_by_type.columns:
            yearly_additions_by_type[col] = 0
    yearly_additions_by_type["Total"] = yearly_additions_by_type["Movie"] + yearly_additions_by_type["TV Show"]
    yearly_additions_by_type["Cumulative"] = yearly_additions_by_type["Total"].cumsum()
    yearly_additions_by_type["Cumulative_Movie"] = yearly_additions_by_type["Movie"].cumsum()
    yearly_additions_by_type["Cumulative_TV_Show"] = yearly_additions_by_type["TV Show"].cumsum()

    peak_addition_year = int(yearly_additions_by_type["Total"].idxmax()) if not yearly_additions_by_type.empty else None
    peak_addition_count = int(yearly_additions_by_type["Total"].max()) if not yearly_additions_by_type.empty else 0

    # Monthly content additions
    monthly_counts_raw = valid_added["content_month"].dropna().astype(int).value_counts()
    monthly_additions = pd.DataFrame(
        {
            "month_num": list(range(1, 13)),
            "month_name": [MONTH_NAMES[m] for m in range(1, 13)],
            "count": [int(monthly_counts_raw.get(m, 0)) for m in range(1, 13)],
        }
    )
    peak_addition_month = (
        str(monthly_additions.loc[monthly_additions["count"].idxmax(), "month_name"])
        if monthly_additions["count"].sum() > 0
        else None
    )

    year_month_heatmap = (
        pd.crosstab(valid_added["content_month"].astype(int), valid_added["content_year_int"])
        .reindex(index=range(1, 13), fill_value=0)
    )
    year_month_heatmap.index = [MONTH_NAMES[m][:3] for m in year_month_heatmap.index]

    # Movie duration analysis
    movie_durations = df["movie_duration_min"].dropna().astype(int)
    movie_duration_stats = (
        {
            "count": int(movie_durations.count()),
            "mean": round(float(movie_durations.mean()), 2),
            "median": round(float(movie_durations.median()), 2),
            "std": round(float(movie_durations.std(ddof=1)), 2) if len(movie_durations) > 1 else 0.0,
            "min": int(movie_durations.min()),
            "q25": round(float(movie_durations.quantile(0.25)), 2),
            "q75": round(float(movie_durations.quantile(0.75)), 2),
            "max": int(movie_durations.max()),
        }
        if not movie_durations.empty
        else {"count": 0, "mean": 0.0, "median": 0.0, "std": 0.0, "min": 0, "q25": 0.0, "q75": 0.0, "max": 0}
    )
    movie_duration_buckets = df["movie_duration_bucket"].dropna().value_counts()

    # TV Show seasons analysis
    tv_seasons = df["tv_seasons"].dropna().astype(int)
    tv_season_counts = tv_seasons.value_counts().sort_index()

    # Catalog lag summary (Movies vs TV Shows)
    lag_by_type = {}
    for ctype in ("Movie", "TV Show"):
        lag_series = df.loc[df["content_type"] == ctype, "catalog_lag_years"].dropna().astype(int)
        lag_by_type[ctype] = {
            "mean": round(float(lag_series.mean()), 2) if not lag_series.empty else None,
            "median": round(float(lag_series.median()), 2) if not lag_series.empty else None,
        }

    kpis = {
        "total_titles": total_titles,
        "movies_count": movies_count,
        "tv_shows_count": tv_shows_count,
        "movies_pct": movies_pct,
        "tv_shows_pct": tv_pct,
        "unique_countries": int(country_counts.shape[0]),
        "unique_genres": int(genre_counts.shape[0]),
        "unique_directors": int(director_counts.shape[0]),
        "unique_actors": int(cast_counts.shape[0]),
        "top_country": str(top_10_countries.index[0]) if not top_10_countries.empty else "Unknown",
        "top_genre": str(top_10_genres.index[0]) if not top_10_genres.empty else "Unknown",
        "top_rating": str(rating_counts.index[0]) if not rating_counts.empty else "Unknown",
        "peak_addition_year": peak_addition_year,
        "peak_addition_count": peak_addition_count,
        "peak_addition_month": peak_addition_month,
        "min_release_year": int(df["release_year"].min()) if df["release_year"].notna().any() else None,
        "max_release_year": int(df["release_year"].max()) if df["release_year"].notna().any() else None,
        "avg_movie_duration_min": movie_duration_stats["mean"],
        "median_movie_duration_min": movie_duration_stats["median"],
        "one_season_tv_pct": (
            round(float((tv_seasons == 1).sum() / len(tv_seasons) * 100), 2) if len(tv_seasons) else 0.0
        ),
        "catalog_lag_by_type": lag_by_type,
    }

    return {
        "kpis": kpis,
        "type_distribution": type_counts,
        "country_counts": country_counts,
        "top_10_countries": top_10_countries,
        "top_10_countries_by_type": top_10_countries_by_type,
        "top_10_tv_countries": top_10_tv_countries,
        "genre_counts": genre_counts,
        "top_10_genres": top_10_genres,
        "top_10_genres_by_type": top_10_genres_by_type,
        "top_category_combos": top_category_combos,
        "rating_counts": rating_counts,
        "rating_by_type": rating_by_type,
        "director_counts": director_counts,
        "top_10_directors": top_10_directors,
        "cast_counts": cast_counts,
        "top_15_actors": top_15_actors,
        "release_year_counts": release_year_counts,
        "release_year_by_type": release_year_by_type,
        "yearly_additions_by_type": yearly_additions_by_type,
        "monthly_additions": monthly_additions,
        "year_month_heatmap": year_month_heatmap,
        "movie_durations": movie_durations,
        "movie_duration_stats": movie_duration_stats,
        "movie_duration_buckets": movie_duration_buckets,
        "tv_season_counts": tv_season_counts,
    }
