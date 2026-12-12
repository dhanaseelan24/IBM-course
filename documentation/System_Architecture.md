# System Architecture Document

**Project:** Netflix Content Catalog & Streaming Strategy Analysis  
**Version:** 1.0  

---

## 1. Overall Project Architecture

The project uses a **decoupled two-tier batch-analytics + client-side presentation architecture**. Offline Python data-engineering modules process the raw Netflix CSV dataset into cleaned tabular data (`cleaned_netflix.csv`), static high-resolution figures (`backend/visualizations/*.png`), and a structured JSON data contract (`backend/output/dashboard_data.json`). The browser-based frontend loads that JSON file directly via HTTP `fetch()` (or manual file selection) and computes interactive KPIs, Chart.js visualizations, and paginated table views entirely on the client.

```mermaid
flowchart LR
    CSV["Raw CSV (netflix_movies.csv)"] --> PY["Python Batch Pipeline (backend/src/)"]
    PY --> OUT_CSV["Cleaned CSV (cleaned_netflix.csv)"]
    PY --> OUT_PNG["Static Charts (backend/visualizations/*.png)"]
    PY --> OUT_JSON["JSON Contract (dashboard_data.json)"]
    OUT_JSON -->|HTTP fetch / FileReader| FE["Interactive Web Dashboard (frontend/)"]
    FE --> KPI["KPI Cards"]
    FE --> CJS["9 Chart.js Charts"]
    FE --> TBL["Searchable Explorer Table"]
```

### Architectural Principles
- **Separation of Concerns:** Business requirements (`Business/`), backend data processing (`backend/`), frontend UI (`frontend/`), technical docs (`documentation/`), and analytical reporting (`report/`) reside in dedicated top-level folders.
- **Immutability of Source Data:** `backend/data/netflix_movies.csv` is read-only; all outputs are written to `backend/output/` and `backend/visualizations/`.
- **Zero Hardcoded Analytics:** The frontend never embeds static numbers; every KPI, chart series, and filter option is derived dynamically from `dashboard_data.json`.

---

## 2. Backend Architecture

The Python backend (`backend/src/`) follows a modular pipeline pattern where each stage is isolated in a single-responsibility module:

| Layer | Module | Responsibility |
| :--- | :--- | :--- |
| **Ingestion** | `data_loading.py` | Encoding detection (`utf-8-sig`, `utf-8`, `cp1252`, `latin1`), CSV structural validation, DataFrame loading, and initial profiling. |
| **Standardization** | `data_cleaning.py` | Duplicate checks, Unicode/whitespace normalization, missing-value imputation, shifted duration-in-rating repair, date parsing, and numeric duration extraction. |
| **Enrichment** | `feature_engineering.py` | Valid-data-gated creation of `content_year`, `content_month`, `duration_value`, `duration_unit`, `content_type`, `primary_country`, `primary_genre`, `catalog_lag_years`, and `movie_duration_bucket`. |
| **Analytics** | `eda.py` | Multi-dimensional aggregations across 15 analytical facets (formats, countries, genres, ratings, directors, actors, durations, seasons, monthly/yearly trends). |
| **Static Reporting** | `visualization.py` | Headless Matplotlib/Seaborn rendering of 11 chart types (13 PNG files) into `backend/visualizations/`. |
| **Orchestration & Export** | `export_data.py` | Executes the end-to-end pipeline and serializes `cleaned_netflix.csv`, `dashboard_data.json`, and `documentation/Dataset_Analysis.md`. |

---

## 3. Frontend Architecture

The frontend (`frontend/`) is a lightweight vanilla web application requiring no build step or server-side template engine:

- **Presentation Layer (`frontend/index.html`, `frontend/css/style.css`):** Responsive Netflix-inspired dark theme (`#141414` base, `#1F1F1F` cards, `#E50914` primary red) with sticky navigation, 5 interactive filter controls, 6 KPI summary cards, 9 chart containers, and a searchable/sortable/paginated Dataset Explorer.
- **State & Aggregation Layer (`frontend/js/filters.js`):** Populates filter dropdowns dynamically from `filter_options`, applies multi-criteria filtering and full-text search, and recomputes all KPIs and chart datasets in a single pass over filtered records.
- **Chart Rendering Layer (`frontend/js/charts.js`):** Wraps Chart.js 4 (`Chart.umd.min.js`) with centralized dark-mode palette defaults, instance lifecycle cleanup (`destroy()` before re-render), and responsive sizing.
- **Controller Layer (`frontend/js/dashboard.js`):** Fetches `../backend/output/dashboard_data.json` (with manual file upload fallback), manages sorting and pagination state, and coordinates UI updates.

---

## 4. Dataset Processing Architecture

The dataset pipeline enforces strict quality gates at every stage:

1. **Header & Alignment Gate:** `verify_csv_structure()` inspects raw CSV rows via Python's `csv.reader` before Pandas ingestion to surface encoding mismatches or malformed row lengths.
2. **Non-Destructive Cleaning:** Missing `director`, `cast`, and `country` values are imputed as `"Unknown"` rather than dropping rows; missing `date_added` rows stay in the catalog (`NaT`) and are excluded only from time-series aggregations.
3. **Valid-Source Feature Gating:** Engineered features (`content_year`, `duration_value`, `primary_country`, `primary_genre`, `catalog_lag_years`) are populated only when source columns pass validation checks.
4. **Exploded Multi-Value Counting:** Comma-separated fields (`country`, `listed_in`, `director`, `cast`) are exploded cleanly in `eda.py` and in `filters.js` so co-productions and multi-genre titles are counted accurately without altering the underlying row count.

---

## 5. Communication Between Python and JavaScript

Python and JavaScript communicate asynchronously via a **static JSON file contract** (`backend/output/dashboard_data.json`):

1. Python writes a structured JSON payload containing `metadata`, `kpis`, `aggregations`, `filter_options`, and compact `records`.
2. When served over HTTP (e.g., `python -m http.server 8000` from the project root), `dashboard.js` issues `fetch("../backend/output/dashboard_data.json")`.
3. Including `records` alongside pre-computed `aggregations` enables **zero-latency client-side cross-filtering**: whenever a user selects a Type, Release Year, Country, Rating, or Genre filter, JavaScript recalculates every KPI and all 9 charts instantaneously in memory without round-tripping to a backend server.
