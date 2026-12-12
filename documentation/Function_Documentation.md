# Function-Level Documentation

**Project:** Netflix Content Catalog & Streaming Strategy Analysis  

This document details all public and key helper functions across the Python backend (`backend/src/`) and JavaScript frontend (`frontend/js/`).

---

## 1. Python Backend Functions (`backend/src/`)

### 1.1 `data_loading.py`

#### `verify_csv_structure(file_path, encodings=("utf-8-sig", "utf-8", "cp1252", "latin1"))`
- **Purpose:** Verify file existence, detect valid text encoding, validate CSV header against `EXPECTED_COLUMNS`, and detect malformed rows before Pandas parsing.
- **Input Parameters:**
  - `file_path` (`Path`): Path to `netflix_movies.csv`.
  - `encodings` (`tuple[str, ...]`): Candidate encodings tried in sequence.
- **Output:** `dict[str, Any]` containing `file_path`, `encoding_detected`, `header`, `raw_data_rows`, `missing_expected_columns`, `extra_columns`, `malformed_row_count`, and `malformed_rows_sample`.
- **Processing Logic:** Reads file text using candidate encodings, parses with `csv.reader`, compares every row's column count against header length, and checks missing/extra expected columns.
- **Dependencies:** `csv`, `io`, `pathlib.Path`.

#### `load_dataset(file_path=None, display_summary=True)`
- **Purpose:** Load `netflix_movies.csv` into a Pandas DataFrame and collect structural and statistical inspection metrics.
- **Input Parameters:**
  - `file_path` (`str | Path | None`): Optional override path; defaults to `DEFAULT_DATA_PATH`.
  - `display_summary` (`bool`): If `True`, prints `head(5)`, `tail(5)`, shape, columns, `info()`, `describe()`, and missing counts.
- **Output:** `tuple[pd.DataFrame, dict[str, Any]]` (`(df, summary)`).
- **Processing Logic:** Calls `verify_csv_structure()`, loads CSV via `pd.read_csv(..., dtype=str)`, trims column names, builds overview via `collect_dataset_overview()`, and optionally prints via `print_dataset_overview()`.
- **Dependencies:** `pandas`, `verify_csv_structure`, `collect_dataset_overview`, `print_dataset_overview`.

#### `collect_dataset_overview(df, structure_info=None)`
- **Purpose:** Compute Milestone 2 & 3.1 inspection metrics without altering raw column values.
- **Input Parameters:** `df` (`pd.DataFrame`), `structure_info` (`dict[str, Any] | None`).
- **Output:** `dict[str, Any]` with shape, columns, dtypes, `info_text`, `head_5`, `tail_5`, `describe_all`, `missing_counts`, `missing_percentages`, `duplicate_full_rows`, `duplicate_show_ids`, and `whitespace_issues`.
- **Processing Logic:** Captures `df.info()` into `io.StringIO()`, computes missing counts/percentages, checks exact and `show_id` duplicates, and detects leading/trailing whitespace across columns.
- **Dependencies:** `io`, `numpy`, `pandas`.

#### `print_dataset_overview(df, summary)`
- **Purpose:** Print formatted Milestone 3.1 inspection report to stdout.
- **Input Parameters:** `df` (`pd.DataFrame`), `summary` (`dict[str, Any]`).
- **Output:** `None`.
- **Processing Logic:** Prints shape, columns, `head(5)`, `tail(5)`, `info()`, `describe(include="all")`, missing values, and duplicate counts.
- **Dependencies:** `pandas`.

---

### 1.2 `data_cleaning.py`

#### `compute_missing_summary(df)`
- **Purpose:** Summarize missing-value counts and percentages per column.
- **Input Parameters:** `df` (`pd.DataFrame`).
- **Output:** `pd.DataFrame` with columns `column`, `missing_count`, `missing_percentage`.
- **Processing Logic:** Sums `df.isna()` and computes `(count / len(df) * 100)` rounded to 2 decimals.
- **Dependencies:** `pandas`.

#### `clean_dataset(raw_df)`
- **Purpose:** Execute the full non-destructive cleaning pipeline and return an audit log of every transformation.
- **Input Parameters:** `raw_df` (`pd.DataFrame`).
- **Output:** `tuple[pd.DataFrame, dict[str, Any]]` (`(cleaned_df, cleaning_log)`).
- **Processing Logic:**
  1. Deep-copies `raw_df` and logs pre-cleaning missing summary.
  2. Drops exact duplicate rows and duplicate `show_id` rows (keeping first).
  3. Normalizes Unicode (`NFKC`), repairs common UTF-8/Latin1 mojibake, strips control chars and extra whitespace via `_normalize_text()`, and cleans comma-separated lists via `_clean_comma_list()`.
  4. Normalizes `type` to `"Movie"` / `"TV Show"`.
  5. Detects and moves duration strings misplaced in `rating` (e.g., `"74 min"`) back to `duration`.
  6. Maps invalid/missing ratings to `"Not Rated"` and standardizes aliases (`UNRATED` -> `UR`, `NOT RATED` -> `NR`).
  7. Imputes missing `director`, `cast`, and `country` with `"Unknown"`.
  8. Parses `date_added` with `pd.to_datetime(..., format="mixed", errors="coerce")` and extracts `year_added` and `month_added`.
  9. Validates `release_year` (`1900 <= year <= current_year + 1`).
  10. Splits `duration` into `duration_num`, `duration_unit_clean`, `movie_duration_min`, and `tv_seasons`, then verifies `string` and `Int64` dtypes.
- **Dependencies:** `datetime`, `re`, `unicodedata`, `numpy`, `pandas`.

---

### 1.3 `feature_engineering.py`

#### `engineer_features(cleaned_df)`
- **Purpose:** Create analytical columns strictly when underlying source fields are valid.
- **Input Parameters:** `cleaned_df` (`pd.DataFrame`).
- **Output:** `pd.DataFrame` enriched with `content_year`, `content_month`, `content_month_name`, `duration_value`, `duration_unit`, `content_type`, `primary_country`, `primary_genre`, `catalog_lag_years`, and `movie_duration_bucket`.
- **Processing Logic:**
  - Masks rows with valid `date_added` to compute `content_year`, `content_month`, and `content_month_name`.
  - Masks rows with positive `duration_num` and non-null `duration_unit_clean` to set `duration_value` and `duration_unit`.
  - Maps valid `type` values (`"Movie"`, `"TV Show"`) into `content_type`.
  - Extracts first comma-separated token (excluding `"Unknown"`) via `_extract_first_token()` for `primary_country` and `primary_genre`.
  - Computes non-negative `catalog_lag_years` (`content_year - release_year`) and assigns runtime buckets via `_categorize_movie_duration()`.
- **Dependencies:** `pandas`.

---

### 1.4 `eda.py`

#### `run_eda(df)`
- **Purpose:** Perform exploratory analysis across all 15 Milestone 3.4 analytical dimensions.
- **Input Parameters:** `df` (`pd.DataFrame`) — feature-engineered catalog DataFrame.
- **Output:** `dict[str, Any]` containing `kpis`, `type_distribution`, `country_counts`, `top_10_countries`, `top_10_countries_by_type`, `top_10_tv_countries`, `genre_counts`, `top_10_genres`, `top_10_genres_by_type`, `top_category_combos`, `rating_counts`, `rating_by_type`, `director_counts`, `top_10_directors`, `cast_counts`, `top_15_actors`, `release_year_counts`, `release_year_by_type`, `yearly_additions_by_type`, `monthly_additions`, `year_month_heatmap`, `movie_durations`, `movie_duration_stats`, `movie_duration_buckets`, and `tv_season_counts`.
- **Processing Logic:** Uses `_explode_multi_value()` and `_explode_with_type()` to accurately aggregate multi-country, multi-genre, multi-director, and multi-cast strings while excluding `"Unknown"` tokens; computes cross-tabs, cumulative additions, Year × Month matrices, and descriptive runtime statistics.
- **Dependencies:** `numpy`, `pandas`, `feature_engineering.MONTH_NAMES`.

---

### 1.5 `visualization.py`

#### `generate_all_visualizations(df, eda_results, output_dir=None)`
- **Purpose:** Generate all 11 Milestone 3.5 Matplotlib/Seaborn chart types (13 PNG images) and save them to `backend/visualizations/`.
- **Input Parameters:**
  - `df` (`pd.DataFrame`): Feature-engineered DataFrame.
  - `eda_results` (`dict[str, Any]`): Output of `run_eda()`.
  - `output_dir` (`str | Path | None`): Target directory; defaults to `DEFAULT_VIZ_DIR`.
- **Output:** `list[str]` — saved PNG file paths.
- **Processing Logic:** Applies Netflix-inspired theme via `_apply_theme()`, invokes individual chart helpers (`_plot_bar_chart`, `_plot_pie_chart`, `_plot_donut_chart`, `_plot_line_chart`, `_plot_histogram`, `_plot_box_plot`, `_plot_area_chart`, `_plot_heatmap`, `_plot_count_plot`, `_plot_stacked_bar_chart`, `_plot_horizontal_bars`), and writes 300-DPI PNGs via `_save_fig()`.
- **Dependencies:** `matplotlib` (`Agg` backend), `seaborn`, `pandas`, `numpy`, `pathlib.Path`.

---

### 1.6 `export_data.py`

#### `build_dashboard_payload(df, eda_results, cleaning_log)`
- **Purpose:** Transform DataFrames, Series, and record rows into a JSON-serializable dictionary matching the frontend contract.
- **Input Parameters:** `df` (`pd.DataFrame`), `eda_results` (`dict[str, Any]`), `cleaning_log` (`dict[str, Any]`).
- **Output:** `dict[str, Any]` with keys `metadata`, `kpis`, `aggregations`, `filter_options`, and `records`.
- **Processing Logic:** Converts Series/DataFrames to lists of native dicts via `_series_to_records()`, builds duration histogram bins via `_build_histogram_bins()`, serializes compact filter-ready title records via `_serialize_records()`, and extracts sorted filter option lists.
- **Dependencies:** `datetime`, `numpy`, `pandas`.

#### `write_dataset_analysis_doc(overview, cleaning_log, doc_path=DEFAULT_DOC_PATH)`
- **Purpose:** Generate `documentation/Dataset_Analysis.md` directly from verified raw CSV inspection metrics and cleaning results.
- **Input Parameters:** `overview` (`dict[str, Any]`), `cleaning_log` (`dict[str, Any]`), `doc_path` (`Path`).
- **Output:** `str` — path to the written markdown document.
- **Processing Logic:** Formats column inventory, data types, missing counts/percentages, duplicates, and cleaning decisions into Markdown tables.
- **Dependencies:** `pathlib.Path`.

#### `run_full_pipeline(data_path=None, output_dir=None, viz_dir=None, doc_path=None, display_summary=True)`
- **Purpose:** Orchestrate the complete Milestone 2 & 3 pipeline from raw CSV to exported CSV, JSON, PNG charts, and dataset analysis doc.
- **Input Parameters:** Optional paths for CSV input, output dir, visualization dir, dataset doc, plus `display_summary` flag.
- **Output:** `dict[str, Any]` containing generated file paths, `kpis`, and `cleaning_log`.
- **Processing Logic:** Sequentially invokes `load_dataset()`, `clean_dataset()`, `engineer_features()`, `run_eda()`, `generate_all_visualizations()`, writes `cleaned_netflix.csv` and `dashboard_data.json`, and writes `Dataset_Analysis.md`.
- **Dependencies:** `data_loading`, `data_cleaning`, `feature_engineering`, `eda`, `visualization`, `json`, `pathlib.Path`.

---

## 2. JavaScript Frontend Functions (`frontend/js/`)

### 2.1 `filters.js` (`window.NetflixFilters`)

#### `populateFilterControls(filterOptions)`
- **Purpose:** Populate all 5 filter `<select>` controls (`Type`, `Release Year`, `Country`, `Rating`, `Genre`) dynamically from JSON metadata.
- **Input Parameters:** `filterOptions` (`Object`).
- **Output:** `void` (mutates DOM `<select>` elements).
- **Processing Logic:** Resets each dropdown with an `"ALL"` option and appends sorted `<option>` elements.
- **Dependencies:** DOM API.

#### `applyFilters(records, filterState)`
- **Purpose:** Filter catalog records by active Content Type, Release Year, Country, Rating, and Genre selections.
- **Input Parameters:** `records` (`Array<Object>`), `filterState` (`Object`).
- **Output:** `Array<Object>` — filtered subset.
- **Processing Logic:** Checks scalar equality for `type`, `release_year`, and `rating`, and array membership (`Array.includes`) for multi-valued `countries` and `genres`.
- **Dependencies:** None (pure JS).

#### `applySearch(records, searchQuery)`
- **Purpose:** Filter records by free-text search query across table fields.
- **Input Parameters:** `records` (`Array<Object>`), `searchQuery` (`string`).
- **Output:** `Array<Object>`.
- **Processing Logic:** Case-insensitive substring match against concatenated `show_id`, `title`, `type`, `director`, `countries`, `release_year`, `rating`, `duration`, and `genres`.
- **Dependencies:** None (pure JS).

#### `computeDashboardMetrics(records)`
- **Purpose:** Compute live KPI totals and all 9 Chart.js dataset payloads directly from filtered records.
- **Input Parameters:** `records` (`Array<Object>`).
- **Output:** `Object` containing `kpis`, `typeSplit`, `yearlyGrowth`, `monthlyAdditions`, `topCountries`, `topGenres`, `ratings`, `durationHistogram`, and `tvSeasons`.
- **Processing Logic:** Single-pass `for..of` accumulation over `records` using `Map`/`Set` structures, followed by sorting, Top-10 slicing, and 15-minute movie duration binning.
- **Dependencies:** None (pure JS).

---

### 2.2 `charts.js` (`window.NetflixCharts`)

#### `renderAllCharts(metrics)`
- **Purpose:** Render or refresh all 9 interactive Chart.js visualizations.
- **Input Parameters:** `metrics` (`Object` produced by `computeDashboardMetrics`).
- **Output:** `void`.
- **Processing Logic:** Applies global dark-theme Chart.js defaults and invokes `upsertChart()` for each canvas (`chart-yearly-growth`, `chart-type-split`, `chart-monthly-additions`, `chart-top-countries`, `chart-country-comparison`, `chart-top-genres`, `chart-ratings`, `chart-movie-duration`, `chart-tv-seasons`), destroying prior instances before recreating.
- **Dependencies:** `Chart.js` (`window.Chart`).

---

### 2.3 `dashboard.js`

#### `fetchDashboardJson()` & `loadPayload(payload)`
- **Purpose:** Load `../backend/output/dashboard_data.json` via `fetch()` (or manual `FileReader` fallback) and initialize filters, charts, KPIs, and table.
- **Input Parameters:** `payload` (`Object` parsed JSON).
- **Output:** `Promise<void>` / `void`.
- **Processing Logic:** Validates `payload.records`, updates status pill and timestamp, populates filters, and triggers `refreshDashboard(true)`.
- **Dependencies:** `window.NetflixFilters`, `window.NetflixCharts`, Fetch API, FileReader API.

#### `refreshDashboard(recomputeCharts = true)` & `renderTable()`
- **Purpose:** Synchronize active filters, search query, KPIs, charts, column sorting (`sortRecords`), and pagination in the Dataset Explorer.
- **Input Parameters:** `recomputeCharts` (`boolean`).
- **Output:** `void`.
- **Processing Logic:** Runs `applyFilters()` -> `applySearch()` -> `computeDashboardMetrics()` -> `renderAllCharts()` -> `sortRecords()` -> slices current page rows -> updates HTML `<tbody>` safely using `escapeHtml()`.
- **Dependencies:** `window.NetflixFilters`, `window.NetflixCharts`, DOM API.
