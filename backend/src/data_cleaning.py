"""Data cleaning and preprocessing pipeline for the Netflix catalog dataset."""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from typing import Any

import numpy as np
import pandas as pd

VALID_RATINGS: set[str] = {
    "G",
    "PG",
    "PG-13",
    "R",
    "NC-17",
    "NR",
    "UR",
    "TV-Y",
    "TV-Y7",
    "TV-Y7-FV",
    "TV-G",
    "TV-PG",
    "TV-14",
    "TV-MA",
}

RATING_ALIASES: dict[str, str] = {
    "UNRATED": "UR",
    "NOT RATED": "NR",
}

DURATION_IN_RATING_PATTERN = re.compile(r"^\s*(\d+)\s*(min|Season|Seasons)\s*$", re.IGNORECASE)
DURATION_PATTERN = re.compile(r"^\s*(\d+)\s*(min|Season|Seasons)\s*$", re.IGNORECASE)


def _normalize_text(value: Any) -> Any:
    """Normalize Unicode encoding, remove control characters, and collapse whitespace."""
    if pd.isna(value):
        return pd.NA
    text = str(value)
    # Repair common UTF-8-as-Latin1 mojibake only when round-trip succeeds cleanly
    if any(marker in text for marker in ("Ã", "Â", "â€")):
        try:
            repaired = text.encode("latin1").decode("utf-8")
            text = repaired
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass

    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if not text or text.lower() in {"nan", "none", "null", "n/a", "na"}:
        return pd.NA
    return text


def _clean_comma_list(value: Any) -> Any:
    """Clean comma-separated metadata fields (country, director, cast, listed_in)."""
    if pd.isna(value):
        return pd.NA
    parts = [part.strip() for part in str(value).split(",")]
    parts = [part for part in parts if part]
    if not parts:
        return pd.NA
    return ", ".join(parts)


def compute_missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return missing value counts and percentages per column."""
    total = len(df)
    missing_counts = df.isna().sum()
    missing_pct = (missing_counts / total * 100).round(2) if total else 0.0
    return pd.DataFrame(
        {
            "column": missing_counts.index,
            "missing_count": missing_counts.values,
            "missing_percentage": missing_pct.values,
        }
    )


def clean_dataset(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """
    Clean and standardize raw netflix_movies DataFrame while preserving original input.

    Returns:
        cleaned_df: Cleaned DataFrame with verified dtypes and parsed duration/date fields.
        cleaning_log: Detailed audit dictionary documenting every transformation.
    """
    df = raw_df.copy(deep=True)
    initial_rows = len(df)

    # 1. Missing values before cleaning
    missing_before = compute_missing_summary(df).to_dict(orient="records")

    # 2. Remove exact duplicate rows and duplicate show_id rows (keep first)
    exact_dups = int(df.duplicated().sum())
    if exact_dups > 0:
        df = df.drop_duplicates(keep="first").reset_index(drop=True)

    show_id_dups = 0
    if "show_id" in df.columns:
        show_id_dups = int(df["show_id"].duplicated().sum())
        if show_id_dups > 0:
            df = df.drop_duplicates(subset=["show_id"], keep="first").reset_index(drop=True)

    # 3. Clean whitespace, encoding artifacts, and formatting across string columns
    text_columns = [
        col
        for col in ["show_id", "type", "title", "director", "cast", "country", "date_added", "rating", "duration", "listed_in", "description"]
        if col in df.columns
    ]
    for col in text_columns:
        df[col] = df[col].map(_normalize_text)

    for list_col in ["director", "cast", "country", "listed_in"]:
        if list_col in df.columns:
            df[list_col] = df[list_col].map(_clean_comma_list)

    # Normalize content type casing
    if "type" in df.columns:
        type_map = {
            "movie": "Movie",
            "movies": "Movie",
            "tv show": "TV Show",
            "tv shows": "TV Show",
        }
        df["type"] = df["type"].map(lambda v: type_map.get(str(v).lower(), v) if pd.notna(v) else pd.NA)

    # 4. Fix known misplaced duration strings inside rating (e.g., '74 min') when duration is missing
    shifted_duration_count = 0
    if {"rating", "duration"}.issubset(df.columns):
        for idx, row in df.iterrows():
            rating_val = row["rating"]
            if pd.notna(rating_val) and DURATION_IN_RATING_PATTERN.match(str(rating_val)):
                if pd.isna(row["duration"]):
                    df.at[idx, "duration"] = str(rating_val).strip()
                df.at[idx, "rating"] = pd.NA
                shifted_duration_count += 1

    # 5. Handle invalid / inconsistent / missing ratings
    invalid_ratings_flagged: list[str] = []
    if "rating" in df.columns:
        def _clean_rating(val: Any) -> str:
            if pd.isna(val):
                return "Not Rated"
            upper_val = str(val).upper().strip()
            upper_val = RATING_ALIASES.get(upper_val, upper_val)
            if upper_val not in VALID_RATINGS:
                invalid_ratings_flagged.append(upper_val)
                return "Not Rated"
            return upper_val

        df["rating"] = df["rating"].map(_clean_rating)

    # 6. Handle missing categorical metadata without deleting rows
    imputed_counts: dict[str, int] = {}
    for col, fill_val in [("director", "Unknown"), ("cast", "Unknown"), ("country", "Unknown")]:
        if col in df.columns:
            missing_n = int(df[col].isna().sum())
            df[col] = df[col].fillna(fill_val)
            imputed_counts[col] = missing_n

    # 7. Parse date_added to datetime and extract year_added & month_added (preserve rows with NaT)
    date_missing_or_invalid = 0
    if "date_added" in df.columns:
        df["date_added"] = pd.to_datetime(df["date_added"], format="mixed", errors="coerce")
        date_missing_or_invalid = int(df["date_added"].isna().sum())
        df["year_added"] = df["date_added"].dt.year.astype("Int64")
        df["month_added"] = df["date_added"].dt.month.astype("Int64")
    else:
        df["date_added"] = pd.NaT
        df["year_added"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
        df["month_added"] = pd.Series(pd.NA, index=df.index, dtype="Int64")

    # 8. Validate release_year
    current_max_year = dt.date.today().year + 1
    invalid_release_years = 0
    if "release_year" in df.columns:
        yr = pd.to_numeric(df["release_year"], errors="coerce")
        invalid_mask = yr.isna() | (yr < 1900) | (yr > current_max_year)
        invalid_release_years = int(invalid_mask.sum())
        yr = yr.where(~invalid_mask, np.nan)
        df["release_year"] = yr.astype("Int64")

    # 9. Separate duration into numerical value & unit, and split movie minutes vs TV seasons
    parsed_num: list[Any] = []
    parsed_unit: list[Any] = []
    movie_mins: list[Any] = []
    tv_seasons: list[Any] = []

    for _, row in df.iterrows():
        dur_val = row.get("duration", pd.NA)
        ctype = row.get("type", pd.NA)
        if pd.notna(dur_val):
            match = DURATION_PATTERN.match(str(dur_val))
        else:
            match = None

        if match:
            num = int(match.group(1))
            raw_unit = match.group(2)
            unit = "min" if raw_unit.lower() == "min" else "Seasons"
            parsed_num.append(num)
            parsed_unit.append(unit)
            if ctype == "Movie" and unit == "min":
                movie_mins.append(num)
                tv_seasons.append(pd.NA)
            elif ctype == "TV Show" and unit == "Seasons":
                movie_mins.append(pd.NA)
                tv_seasons.append(num)
            else:
                movie_mins.append(pd.NA)
                tv_seasons.append(pd.NA)
        else:
            parsed_num.append(pd.NA)
            parsed_unit.append(pd.NA)
            movie_mins.append(pd.NA)
            tv_seasons.append(pd.NA)

    df["duration_num"] = pd.Series(parsed_num, index=df.index, dtype="Int64")
    df["duration_unit_clean"] = pd.Series(parsed_unit, index=df.index, dtype="string")
    df["movie_duration_min"] = pd.Series(movie_mins, index=df.index, dtype="Int64")
    df["tv_seasons"] = pd.Series(tv_seasons, index=df.index, dtype="Int64")

    # 10. Verify string dtypes cleanly
    for str_col in ["show_id", "type", "title", "director", "cast", "country", "rating", "duration", "listed_in", "description"]:
        if str_col in df.columns:
            df[str_col] = df[str_col].astype("string")

    missing_after = compute_missing_summary(df).to_dict(orient="records")

    cleaning_log = {
        "initial_rows": initial_rows,
        "final_rows": len(df),
        "exact_duplicates_removed": exact_dups,
        "duplicate_show_ids_removed": show_id_dups,
        "imputed_unknown_counts": imputed_counts,
        "date_added_missing_or_unparsed": date_missing_or_invalid,
        "shifted_duration_from_rating_fixed": shifted_duration_count,
        "invalid_ratings_flagged": sorted(set(invalid_ratings_flagged)),
        "invalid_release_years_nulled": invalid_release_years,
        "missing_before": missing_before,
        "missing_after": missing_after,
        "verified_dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
    }
    return df, cleaning_log
