"""Feature engineering module for the cleaned Netflix catalog dataset."""

from __future__ import annotations

from typing import Any

import pandas as pd

MONTH_NAMES: dict[int, str] = {
    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December",
}


def _extract_first_token(value: Any, invalid_markers: set[str] | None = None) -> Any:
    """Return the first comma-separated token if source value is valid, otherwise pd.NA."""
    if pd.isna(value):
        return pd.NA
    text = str(value).strip()
    if not text or (invalid_markers and text.lower() in invalid_markers):
        return pd.NA
    first = text.split(",")[0].strip()
    if not first or (invalid_markers and first.lower() in invalid_markers):
        return pd.NA
    return first


def _categorize_movie_duration(minutes: Any) -> Any:
    """Assign a duration tier bucket when movie runtime is a valid positive integer."""
    if pd.isna(minutes):
        return pd.NA
    val = int(minutes)
    if val <= 0:
        return pd.NA
    if val < 60:
        return "Short (< 60 min)"
    if val <= 120:
        return "Standard (60-120 min)"
    return "Long (> 120 min)"


def engineer_features(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    """
    Derive analytical features from the cleaned Netflix DataFrame.

    Features are populated only when their underlying source values are valid:
      - content_year, content_month, content_month_name
      - duration_value, duration_unit
      - content_type
      - primary_country, primary_genre
      - catalog_lag_years, movie_duration_bucket
    """
    df = cleaned_df.copy(deep=True)

    # Temporal features from valid date_added
    valid_date_mask = df["date_added"].notna() if "date_added" in df.columns else pd.Series(False, index=df.index)
    df["content_year"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
    df["content_month"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
    df["content_month_name"] = pd.Series(pd.NA, index=df.index, dtype="string")

    if valid_date_mask.any():
        df.loc[valid_date_mask, "content_year"] = df.loc[valid_date_mask, "date_added"].dt.year.astype("Int64")
        df.loc[valid_date_mask, "content_month"] = df.loc[valid_date_mask, "date_added"].dt.month.astype("Int64")
        df.loc[valid_date_mask, "content_month_name"] = (
            df.loc[valid_date_mask, "content_month"].map(lambda m: MONTH_NAMES.get(int(m), pd.NA)).astype("string")
        )

    # Duration features from valid parsed duration
    valid_dur_mask = (
        df["duration_num"].notna()
        & (df["duration_num"] > 0)
        & df["duration_unit_clean"].notna()
    )
    df["duration_value"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
    df["duration_unit"] = pd.Series(pd.NA, index=df.index, dtype="string")
    df.loc[valid_dur_mask, "duration_value"] = df.loc[valid_dur_mask, "duration_num"]
    df.loc[valid_dur_mask, "duration_unit"] = df.loc[valid_dur_mask, "duration_unit_clean"]

    # Content type from valid normalized type
    valid_types = {"Movie", "TV Show"}
    df["content_type"] = df["type"].map(lambda v: v if pd.notna(v) and str(v) in valid_types else pd.NA).astype("string")

    # Primary country & primary genre (only when source metadata is known/valid)
    df["primary_country"] = df["country"].map(lambda v: _extract_first_token(v, {"unknown"})).astype("string")
    df["primary_genre"] = df["listed_in"].map(lambda v: _extract_first_token(v, {"unknown"})).astype("string")

    # Catalog lag (years between release_year and content_year when non-negative and both valid)
    df["catalog_lag_years"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
    if {"content_year", "release_year"}.issubset(df.columns):
        lag_mask = df["content_year"].notna() & df["release_year"].notna()
        lag_vals = df.loc[lag_mask, "content_year"] - df.loc[lag_mask, "release_year"]
        valid_lag_idx = lag_vals[lag_vals >= 0].index
        df.loc[valid_lag_idx, "catalog_lag_years"] = lag_vals.loc[valid_lag_idx].astype("Int64")

    # Movie runtime bucket
    df["movie_duration_bucket"] = (
        df["movie_duration_min"].map(_categorize_movie_duration).astype("string")
        if "movie_duration_min" in df.columns
        else pd.Series(pd.NA, index=df.index, dtype="string")
    )

    return df
