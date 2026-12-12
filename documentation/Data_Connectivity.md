# Data Connectivity Document

**Project:** Netflix Content Catalog & Streaming Strategy Analysis  

---

## 1. Connectivity Strategy Overview

The Python backend and the HTML/CSS/JavaScript frontend are connected through a **file-based JSON data exchange contract** stored at:

- `backend/output/dashboard_data.json` (primary dashboard payload)
- `backend/output/cleaned_netflix.csv` (cleaned tabular dataset for external BI tools or spreadsheet inspection)

This static-JSON pattern requires zero database or persistent application server overhead while enabling instant client-side filtering and full reproducibility.

---

## 2. How the Frontend Receives Processed Data

1. **Backend Generation (`backend/src/export_data.py`):**
   - `run_full_pipeline()` reads `backend/data/netflix_movies.csv`, cleans and enriches the dataset, computes EDA summaries, and writes `backend/output/dashboard_data.json`.
2. **HTTP Serving:**
   - Serving the workspace root via any static HTTP server (e.g., `python -m http.server 8000`) exposes both `/frontend/` and `/backend/output/dashboard_data.json` on the same origin.
3. **Client Fetch (`frontend/js/dashboard.js`):**
   - On `DOMContentLoaded`, `fetchDashboardJson()` executes `fetch("../backend/output/dashboard_data.json", { cache: "no-store" })`.
4. **Offline / `file://` Fallback:**
   - If the HTML file is opened directly via `file://` (where browser CORS policies block relative `fetch()` calls) or before `export_data.py` has been executed, the UI displays a connectivity banner allowing the user to select `dashboard_data.json` directly through `<input type="file">` (`FileReader` API).

---

## 3. JSON Data Contract Schema (`dashboard_data.json`)

```json
{
  "metadata": {
    "generated_at_utc": "ISO-8601 timestamp",
    "initial_rows": 8808,
    "cleaned_rows": 8808,
    "duplicates_removed": 0
  },
  "kpis": {
    "total_titles": 8808,
    "movies_count": 6131,
    "tv_shows_count": 2677
  },
  "aggregations": {
    "type_distribution": [],
    "yearly_additions": [],
    "monthly_additions": [],
    "top_10_countries": [],
    "top_10_genres": [],
    "rating_by_type": [],
    "movie_duration_histogram": [],
    "tv_season_counts": []
  },
  "filter_options": {
    "types": ["Movie", "TV Show"],
    "countries": [],
    "genres": [],
    "ratings": [],
    "release_years": [],
    "content_years": []
  },
  "records": [
    {
      "show_id": "s1",
      "title": "...",
      "type": "Movie",
      "director": "...",
      "primary_country": "United States",
      "countries": ["United States"],
      "primary_genre": "Documentaries",
      "genres": ["Documentaries"],
      "release_year": 2020,
      "content_year": 2021,
      "content_month": 9,
      "rating": "PG-13",
      "duration": "90 min",
      "duration_value": 90,
      "duration_unit": "min"
    }
  ]
}
```

### Why Both `aggregations` and `records` Are Included
- `aggregations` provides pre-validated backend summary benchmarks directly from Pandas/NumPy.
- `records` empowers `filters.js` to perform **live multi-dimensional cross-filtering** (e.g., filtering by *Country = India* AND *Type = TV Show* AND *Rating = TV-MA*) and recalculate all KPIs, all 9 charts, and the paginated table instantaneously in the browser.

---

## 4. Optional Live Backend API Extension (Proposal Only)

For future production scaling (e.g., datasets exceeding 100,000+ titles, real-time database updates, or multi-user authentication), the static JSON exchange can optionally be upgraded to a live REST API using **FastAPI** or **Flask** *(proposed for future consideration—not introduced in the current static architecture without approval)*:

| Proposed Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/health` | `GET` | Service & dataset readiness check |
| `/api/summary` | `GET` | Server-computed KPIs and filtered chart aggregations via query params (`?type=Movie&country=India`) |
| `/api/titles` | `GET` | Server-side paginated, sorted, and searched catalog records (`?page=1&limit=25&q=...`) |

- **Why FastAPI / Flask fits:** Both frameworks integrate natively with the existing `backend/src/` Python modules (`data_loading`, `data_cleaning`, `feature_engineering`, `eda`), requiring only thin HTTP route wrappers around `run_eda()` and Pandas query filters.
