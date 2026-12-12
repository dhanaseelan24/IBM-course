# Data Flow Document

**Project:** Netflix Content Catalog & Streaming Strategy Analysis  
**Pipeline Entrypoint:** `backend/src/export_data.py` (`run_full_pipeline`)  

---

## End-to-End Data Flow Diagram

```mermaid
flowchart TD
    A["1. Original CSV (backend/data/netflix_movies.csv)"] --> B["2. Python Data Loading (data_loading.py)"]
    B --> C["3. Data Cleaning (data_cleaning.py)"]
    C --> D["4. Feature Engineering (feature_engineering.py)"]
    D --> E["5. Exploratory Data Analysis (eda.py)"]
    D --> F1["6a. Cleaned CSV Export (cleaned_netflix.csv)"]
    E --> F2["6b. Static Charts (visualization.py -> PNGs)"]
    E --> G["7. Aggregation & JSON Serialization (export_data.py)"]
    G --> H["8. JSON File (backend/output/dashboard_data.json)"]
    H --> I["9. JS Data Loading (dashboard.js fetch / FileReader)"]
    I --> J["10. Client Filter & Aggregation (filters.js)"]
    J --> K["11. Interactive Dashboard (charts.js + KPIs + Table)"]
```

---

## Stage-by-Stage Transformation Flow

### Stage 1: Original CSV (`backend/data/netflix_movies.csv`)
- Raw OTT catalog export containing 12 expected columns (`show_id`, `type`, `title`, `director`, `cast`, `country`, `date_added`, `release_year`, `rating`, `duration`, `listed_in`, `description`).
- Never modified in place.

### Stage 2: Python Data Loading (`data_loading.py`)
- `verify_csv_structure()` tests encoding (`utf-8-sig`, `utf-8`, `cp1252`, `latin1`), checks headers against `EXPECTED_COLUMNS`, and flags column-count mismatches.
- `load_dataset()` reads the CSV into a `pandas.DataFrame` with `dtype=str` so raw values can be inspected cleanly, then calls `collect_dataset_overview()` to record shape, dtypes, `head(5)`, `tail(5)`, `describe()`, missing percentages, duplicates, and whitespace anomalies.

### Stage 3: Data Cleaning (`data_cleaning.py`)
- `clean_dataset()` creates a deep copy and applies:
  - Deduplication of exact duplicate rows and duplicate `show_id` entries.
  - Unicode NFKC normalization, mojibake repair, control-character removal, and whitespace trimming across string columns.
  - Comma-separated list trimming (`director`, `cast`, `country`, `listed_in`).
  - Type standardization (`Movie` / `TV Show`).
  - Recovery of misplaced duration strings in `rating` (e.g., `"74 min"`) into `duration`.
  - Rating validation and standardization (`Not Rated` for invalid/missing values, alias mapping for `UNRATED` -> `UR`, `NOT RATED` -> `NR`).
  - Imputation of missing `director`, `cast`, and `country` with `"Unknown"`.
  - Datetime parsing of `date_added` (`year_added`, `month_added`) and numeric bounds validation of `release_year`.
  - Separation of `duration` into `duration_num`, `duration_unit_clean`, `movie_duration_min`, and `tv_seasons`.

### Stage 4: Feature Engineering (`feature_engineering.py`)
- `engineer_features()` creates analytical columns gated by source validity:
  - `content_year`, `content_month`, `content_month_name` (when `date_added` is valid)
  - `duration_value`, `duration_unit` (when `duration` parsed cleanly)
  - `content_type` (`Movie` or `TV Show`)
  - `primary_country`, `primary_genre` (first comma-separated token when not `"Unknown"`)
  - `catalog_lag_years` (`content_year - release_year` when non-negative)
  - `movie_duration_bucket` (`Short (< 60 min)`, `Standard (60-120 min)`, `Long (> 120 min)`)

### Stage 5: Exploratory Data Analysis (`eda.py`)
- `run_eda()` computes KPI metrics, Movies vs TV Shows split, exploded Top-10 countries/genres/directors, Top-15 actors, rating-by-type cross-tabs, movie runtime descriptive statistics, TV Show season distributions, yearly additions + cumulative totals, monthly seasonality, and a Year × Month matrix.

### Stage 6: Static Visualization & Cleaned CSV Export
- `generate_all_visualizations()` renders 13 high-resolution PNG charts covering 11 chart types into `backend/visualizations/`.
- `featured_df.to_csv()` writes `backend/output/cleaned_netflix.csv`.

### Stage 7: JSON Export (`export_data.py`)
- `build_dashboard_payload()` converts Pandas Series/DataFrames into native JSON primitives (`int`, `float`, `str`, `list`, `dict`) and builds compact `records` plus `filter_options`, writing `backend/output/dashboard_data.json`.

### Stage 8: JavaScript Data Loading (`dashboard.js`)
- `fetchDashboardJson()` loads `../backend/output/dashboard_data.json` asynchronously on `DOMContentLoaded` (with a manual `<input type="file">` fallback if needed).

### Stage 9: Interactive Dashboard Rendering (`filters.js` & `charts.js`)
- `populateFilterControls()` initializes dropdowns for Content Type, Release Year, Country, Rating, and Genre.
- On load and on every filter change, `applyFilters()` subsets `records`, `computeDashboardMetrics()` recalculates KPIs and all 9 chart datasets, `renderAllCharts()` updates Chart.js canvases, and `renderTable()` updates the searchable, sortable, paginated Dataset Explorer.
