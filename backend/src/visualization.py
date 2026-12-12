"""Matplotlib and Seaborn visualization generator for Netflix catalog EDA."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

DEFAULT_VIZ_DIR = Path(__file__).resolve().parents[1] / "visualizations"

NETFLIX_RED = "#E50914"
NETFLIX_DARK_RED = "#B20710"
NETFLIX_CHARCOAL = "#221F1F"
NETFLIX_SLATE = "#564D4D"
NETFLIX_LIGHT = "#F5F5F1"
ACCENT_BLUE = "#2B6CB0"


def _apply_theme() -> None:
    """Configure consistent publication-quality Matplotlib/Seaborn styling."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "#FAFAFA",
            "axes.edgecolor": "#CCCCCC",
            "axes.titlesize": 14,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "axes.labelweight": "bold",
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "legend.frameon": True,
            "legend.facecolor": "white",
            "savefig.dpi": 300,
        }
    )


def _save_fig(fig: plt.Figure, output_path: Path) -> str:
    """Save figure safely with tight layout and release memory."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return str(output_path)


def _plot_bar_chart(eda_results: dict[str, Any], out_dir: Path) -> str | None:
    """1. Bar Chart: Content Rating Distribution."""
    ratings = eda_results["rating_counts"]
    if ratings.empty:
        return None
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(ratings.index.astype(str), ratings.values, color=NETFLIX_RED, edgecolor=NETFLIX_CHARCOAL, linewidth=0.7)
    ax.set_title("Content Rating Distribution (Bar Chart)")
    ax.set_xlabel("Maturity Rating")
    ax.set_ylabel("Number of Titles")
    plt.xticks(rotation=35, ha="right")
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f"{int(height):,}", xy=(bar.get_x() + bar.get_width() / 2, height), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=8.5)
    return _save_fig(fig, out_dir / "01_rating_distribution_bar.png")


def _plot_pie_chart(eda_results: dict[str, Any], out_dir: Path) -> str | None:
    """2. Pie Chart: Movies vs TV Shows Distribution."""
    type_dist = eda_results["type_distribution"]
    if type_dist.empty:
        return None
    fig, ax = plt.subplots(figsize=(7, 6))
    colors = [NETFLIX_RED if label == "Movie" else NETFLIX_CHARCOAL for label in type_dist.index]
    ax.pie(
        type_dist.values,
        labels=type_dist.index.astype(str),
        autopct="%1.1f%%",
        startangle=140,
        colors=colors,
        textprops={"fontsize": 11, "fontweight": "bold"},
        wedgeprops={"edgecolor": "white", "linewidth": 2},
    )
    ax.set_title("Movies vs TV Shows Share (Pie Chart)")
    return _save_fig(fig, out_dir / "02_content_type_pie.png")


def _plot_donut_chart(eda_results: dict[str, Any], out_dir: Path) -> str | None:
    """3. Donut Chart: Catalog Composition."""
    type_dist = eda_results["type_distribution"]
    if type_dist.empty:
        return None
    fig, ax = plt.subplots(figsize=(7, 6))
    colors = [NETFLIX_RED if label == "Movie" else NETFLIX_CHARCOAL for label in type_dist.index]
    wedges, texts, autotexts = ax.pie(
        type_dist.values,
        labels=type_dist.index.astype(str),
        autopct="%1.1f%%",
        pctdistance=0.78,
        startangle=90,
        colors=colors,
        wedgeprops={"width": 0.42, "edgecolor": "white", "linewidth": 2.5},
        textprops={"fontsize": 11, "fontweight": "bold"},
    )
    for autotext in autotexts:
        autotext.set_color("white")
    total = int(type_dist.sum())
    ax.text(0, 0, f"Total Titles\n{total:,}", ha="center", va="center", fontsize=12, fontweight="bold", color=NETFLIX_CHARCOAL)
    ax.set_title("Catalog Composition: Movies vs TV Shows (Donut Chart)")
    return _save_fig(fig, out_dir / "03_content_type_donut.png")


def _plot_line_chart(eda_results: dict[str, Any], out_dir: Path) -> str | None:
    """4. Line Chart: Yearly Content Additions Over Time."""
    yearly = eda_results["yearly_additions_by_type"]
    if yearly.empty:
        return None
    fig, ax = plt.subplots(figsize=(11, 5.5))
    years = yearly.index.astype(int)
    ax.plot(years, yearly["Total"], marker="o", linewidth=2.5, color=NETFLIX_CHARCOAL, label="Total Additions")
    ax.plot(years, yearly["Movie"], marker="s", linewidth=2.2, color=NETFLIX_RED, label="Movies")
    ax.plot(years, yearly["TV Show"], marker="^", linewidth=2.2, color=ACCENT_BLUE, label="TV Shows")
    ax.set_title("Yearly Netflix Content Additions Over Time (Line Chart)")
    ax.set_xlabel("Year Added")
    ax.set_ylabel("Titles Added")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    return _save_fig(fig, out_dir / "04_yearly_additions_line.png")


def _plot_horizontal_bars(eda_results: dict[str, Any], out_dir: Path) -> list[str]:
    """5. Horizontal Bar Charts: Top 10 Countries, Top 10 Genres, Top 10 Directors."""
    saved: list[str] = []
    specs = [
        ("top_10_countries", "Top 10 Content-Contributing Countries (Horizontal Bar Chart)", "Number of Titles", "05_top_10_countries_hbar.png", NETFLIX_RED),
        ("top_10_genres", "Top 10 Most Popular Genres (Horizontal Bar Chart)", "Number of Titles", "05b_top_10_genres_hbar.png", NETFLIX_DARK_RED),
        ("top_10_directors", "Top 10 Prolific Directors (Horizontal Bar Chart)", "Number of Titles", "05c_top_10_directors_hbar.png", NETFLIX_CHARCOAL),
    ]
    for key, title, xlabel, filename, color in specs:
        series = eda_results[key]
        if series.empty:
            continue
        sorted_series = series.sort_values(ascending=True)
        fig, ax = plt.subplots(figsize=(10, 5.8))
        bars = ax.barh(sorted_series.index.astype(str), sorted_series.values, color=color, edgecolor="#111111", linewidth=0.5)
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        for bar in bars:
            width = bar.get_width()
            ax.annotate(f"{int(width):,}", xy=(width, bar.get_y() + bar.get_height() / 2), xytext=(4, 0), textcoords="offset points", ha="left", va="center", fontsize=9)
        saved.append(_save_fig(fig, out_dir / filename))
    return saved


def _plot_histogram(eda_results: dict[str, Any], out_dir: Path) -> str | None:
    """6. Histogram: Movie Duration Distribution."""
    durations = eda_results["movie_durations"]
    if durations.empty:
        return None
    stats = eda_results["movie_duration_stats"]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.histplot(durations, bins=30, kde=True, color=NETFLIX_RED, edgecolor="white", ax=ax)
    ax.axvline(stats["mean"], color=NETFLIX_CHARCOAL, linestyle="--", linewidth=1.8, label=f"Mean: {stats['mean']} min")
    ax.axvline(stats["median"], color=ACCENT_BLUE, linestyle=":", linewidth=2.0, label=f"Median: {stats['median']} min")
    ax.set_title("Movie Duration Distribution in Minutes (Histogram)")
    ax.set_xlabel("Duration (Minutes)")
    ax.set_ylabel("Number of Movies")
    ax.legend()
    return _save_fig(fig, out_dir / "06_movie_duration_histogram.png")


def _plot_box_plot(df: pd.DataFrame, out_dir: Path) -> str | None:
    """7. Box Plot: Release Year Spread by Content Type."""
    plot_df = df.dropna(subset=["release_year", "content_type"]).copy()
    if plot_df.empty:
        return None
    plot_df["release_year_int"] = plot_df["release_year"].astype(int)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    sns.boxplot(
        data=plot_df,
        x="content_type",
        y="release_year_int",
        hue="content_type",
        palette={"Movie": NETFLIX_RED, "TV Show": NETFLIX_CHARCOAL},
        legend=False,
        ax=ax,
    )
    ax.set_title("Release Year Distribution: Movies vs TV Shows (Box Plot)")
    ax.set_xlabel("Content Type")
    ax.set_ylabel("Release Year")
    return _save_fig(fig, out_dir / "07_release_year_boxplot.png")


def _plot_area_chart(eda_results: dict[str, Any], out_dir: Path) -> str | None:
    """8. Area Chart: Cumulative Catalog Growth by Type."""
    yearly = eda_results["yearly_additions_by_type"]
    if yearly.empty:
        return None
    fig, ax = plt.subplots(figsize=(11, 5.5))
    years = yearly.index.astype(int)
    ax.stackplot(
        years,
        yearly["Cumulative_Movie"],
        yearly["Cumulative_TV_Show"],
        labels=["Movies (Cumulative)", "TV Shows (Cumulative)"],
        colors=[NETFLIX_RED, NETFLIX_CHARCOAL],
        alpha=0.82,
    )
    ax.set_title("Cumulative Netflix Catalog Growth Over Time (Area Chart)")
    ax.set_xlabel("Year Added")
    ax.set_ylabel("Cumulative Titles")
    ax.legend(loc="upper left")
    return _save_fig(fig, out_dir / "08_cumulative_growth_area.png")


def _plot_heatmap(eda_results: dict[str, Any], out_dir: Path) -> str | None:
    """9. Heatmap: Monthly vs Yearly Content Additions."""
    heatmap_df = eda_results["year_month_heatmap"]
    if heatmap_df.empty:
        return None
    # Show up to the most recent 12 years so cells remain readable
    if heatmap_df.shape[1] > 12:
        heatmap_df = heatmap_df.iloc[:, -12:]
    fig, ax = plt.subplots(figsize=(12, 6.2))
    sns.heatmap(heatmap_df, annot=True, fmt="d", cmap="Reds", linewidths=0.5, linecolor="white", ax=ax)
    ax.set_title("Monthly vs Yearly Content Additions (Heatmap)")
    ax.set_xlabel("Year Added")
    ax.set_ylabel("Month")
    return _save_fig(fig, out_dir / "09_monthly_yearly_heatmap.png")


def _plot_count_plot(df: pd.DataFrame, out_dir: Path) -> str | None:
    """10. Count Plot: Content Ratings by Content Type."""
    plot_df = df.dropna(subset=["rating", "content_type"]).copy()
    if plot_df.empty:
        return None
    order = plot_df["rating"].value_counts().index.tolist()
    fig, ax = plt.subplots(figsize=(11, 5.8))
    sns.countplot(
        data=plot_df,
        x="rating",
        hue="content_type",
        order=order,
        palette={"Movie": NETFLIX_RED, "TV Show": NETFLIX_CHARCOAL},
        ax=ax,
    )
    ax.set_title("Content Ratings by Type (Seaborn Count Plot)")
    ax.set_xlabel("Rating")
    ax.set_ylabel("Title Count")
    ax.legend(title="Content Type")
    plt.xticks(rotation=35, ha="right")
    return _save_fig(fig, out_dir / "10_rating_by_type_countplot.png")


def _plot_stacked_bar_chart(eda_results: dict[str, Any], out_dir: Path) -> str | None:
    """11. Stacked Bar Chart: Top 10 Countries Split by Movies vs TV Shows."""
    top_countries = eda_results["top_10_countries_by_type"]
    if top_countries.empty:
        return None
    plot_df = top_countries[["Movie", "TV Show"]].iloc[::-1]
    fig, ax = plt.subplots(figsize=(10.5, 6))
    plot_df.plot(kind="barh", stacked=True, color=[NETFLIX_RED, NETFLIX_CHARCOAL], edgecolor="white", ax=ax)
    ax.set_title("Top 10 Countries: Movies vs TV Shows (Stacked Bar Chart)")
    ax.set_xlabel("Number of Titles")
    ax.set_ylabel("Country")
    ax.legend(title="Content Type", loc="lower right")
    return _save_fig(fig, out_dir / "11_top_countries_type_stacked_bar.png")


def generate_all_visualizations(
    df: pd.DataFrame,
    eda_results: dict[str, Any],
    output_dir: str | Path | None = None,
) -> list[str]:
    """Generate all 11 Milestone 3.5 Matplotlib/Seaborn charts and return saved file paths."""
    _apply_theme()
    out_dir = Path(output_dir) if output_dir else DEFAULT_VIZ_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    saved_files: list[str] = []
    single_generators = [
        _plot_bar_chart(eda_results, out_dir),
        _plot_pie_chart(eda_results, out_dir),
        _plot_donut_chart(eda_results, out_dir),
        _plot_line_chart(eda_results, out_dir),
        _plot_histogram(eda_results, out_dir),
        _plot_box_plot(df, out_dir),
        _plot_area_chart(eda_results, out_dir),
        _plot_heatmap(eda_results, out_dir),
        _plot_count_plot(df, out_dir),
        _plot_stacked_bar_chart(eda_results, out_dir),
    ]
    for path in single_generators:
        if path:
            saved_files.append(path)

    saved_files.extend(_plot_horizontal_bars(eda_results, out_dir))
    return saved_files
