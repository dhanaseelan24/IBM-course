# Business Requirement Document (BRD)

**Project Name:** Netflix Content Catalog & Streaming Strategy Analysis  
**Dataset:** `netflix_movies.csv`  
**Business Domain:** Entertainment and Media (OTT Streaming Services)  
**Document Version:** 1.0  

---

## 1. Business Introduction

In the rapidly evolving Over-The-Top (OTT) video streaming industry, content catalog composition is one of the strongest levers for subscriber acquisition, engagement, and retention. This project establishes an end-to-end data analytics pipeline and interactive web-based executive dashboard built around the `netflix_movies.csv` dataset. Using Python (`Pandas`, `NumPy`, `Matplotlib`, `Seaborn`) for backend data processing and exploratory analysis—paired with a responsive `HTML`, `CSS`, and `JavaScript` frontend—the solution transforms raw catalog metadata into actionable content-strategy intelligence.

---

## 2. Business Background

Global OTT streaming platforms face intensifying competition, rising content acquisition/production costs, and shifting viewer preferences across regions, formats, and genres. Strategic decision-makers need clear visibility into:

- How the catalog balances **Movies vs. TV Shows** over time.
- Which **countries and regional markets** supply the bulk of available titles and how format preferences vary geographically.
- Which **genres/categories** and **maturity ratings** dominate or remain underserved.
- How **content release timing vs. platform addition cadence** reflects catalog freshness and licensing cycles.
- Which **directors, cast members, and runtime profiles** recur across high-volume catalog segments.

Historically, raw metadata exports contain missing values (such as unattributed directors, cast, or countries), inconsistent date strings, and multi-valued fields (e.g., comma-separated genres or countries), preventing business stakeholders from directly extracting reliable trends without structured preprocessing and visualization.

---

## 3. Business Objectives

1. **Standardize & Clean Catalog Data:** Build a reproducible Python data pipeline that resolves missing values, normalizes dates and durations, and engineers analytical features without altering source data integrity.
2. **Quantify Catalog Composition & Growth:** Measure historical additions, release-year distributions, and the structural shift between Movies and TV Shows.
3. **Uncover Regional & Genre Concentration:** Identify top content-producing countries, dominant genres/categories, and cross-market format specialization.
4. **Profile Talent & Content Formats:** Evaluate prolific directors, frequent cast members, maturity rating distributions, and movie runtime / TV season patterns.
5. **Deliver Self-Service Visual Insights:** Provide both static publication-grade visualizations and an interactive browser-based dashboard with dynamic filtering for business stakeholders.

---

## 4. Business Requirements

| Requirement ID | Category | Description | Priority |
| :--- | :--- | :--- | :--- |
| **BR-01** | Data Ingestion | Load `netflix_movies.csv` reliably with schema validation and row/column profiling. | High |
| **BR-02** | Data Quality | Handle missing values, duplicate records, whitespace anomalies, and malformed `date_added` / `duration` fields systematically. | High |
| **BR-03** | Feature Engineering | Derive `year_added`, `month_added`, `content_age`, primary country, primary genre, numeric duration (`duration_minutes` / `seasons_count`), and duration buckets. | High |
| **BR-04** | Exploratory Analysis | Compute summary statistics, trend series, top-N rankings, and segment comparisons across all defined business questions. | High |
| **BR-05** | Static Reporting Charts | Generate clear, high-resolution `Matplotlib`/`Seaborn` charts exported to `backend/visualizations/`. | Medium |
| **BR-06** | Structured Data Export | Export cleaned tabular data (`cleaned_netflix.csv`) and pre-aggregated + filterable JSON (`dashboard_data.json`) for the frontend. | High |
| **BR-07** | Interactive Dashboard | Present KPI cards, interactive charts, and multi-criteria filters (Type, Country, Genre, Rating, Year) in a web UI. | High |
| **BR-08** | Documentation & Report | Deliver complete technical documentation and an executive Business Analysis Report summarizing findings. | Medium |

---

## 5. Business Problems

Key business challenges addressed by this project (detailed further in [Business_Problems.md](./Business_Problems.md)):

1. **Format Allocation Imbalance:** Evaluating whether the library over-indexes on Movies vs. TV Shows and how that ratio has evolved.
2. **Geographic Concentration Risk:** Identifying reliance on top content-producing countries and spotting under-represented international markets.
3. **Genre Saturation vs. White Space:** Determining which categories (`listed_in`) dominate and where niche opportunities exist.
4. **Acquisition & Licensing Cadence:** Understanding peak addition years, seasonality (`month_added`), and the lag between `release_year` and platform addition.
5. **Audience & Rating Alignment:** Assessing maturity rating distribution across Movies and TV Shows to ensure balanced family, teen, and adult programming.
6. **Talent & Runtime Optimization:** Identifying prolific directors/actors and typical movie lengths or TV season counts to guide commissioning standards.

---

## 6. Project Scope

### In Scope
- Ingestion, cleaning, and feature engineering of `netflix_movies.csv` located in `backend/data/`.
- Modular Python scripts in `backend/src/` covering loading, cleaning, feature engineering, EDA, visualization, and JSON/CSV export.
- Exploratory Data Analysis notebooks/artifacts and static PNG charts in `backend/visualizations/`.
- Interactive client-side dashboard (`frontend/`) built with HTML, CSS, and JavaScript consuming `backend/output/dashboard_data.json`.
- Full business, architectural, and analytical documentation (`Business/`, `documentation/`, `report/`).

### Out of Scope
- Real-time streaming API integration or live scraping of Netflix production servers.
- Subscriber-level watch-time, clickstream, churn, or revenue data (not present in catalog metadata).
- Predictive machine learning recommendation engines or user authentication systems.

---

## 7. Stakeholders

| Stakeholder Role | Interest & Responsibility | Key Decisions Supported |
| :--- | :--- | :--- |
| **Content Acquisition & Licensing Team** | Catalog gaps, top-producing countries, release-to-addition lag | Regional licensing budgets, catalog expansion priorities |
| **Content Strategy & Originals Leadership** | Movies vs. TV Shows mix, genre saturation, maturity ratings | Greenlighting ratios, format mix targets |
| **Regional Marketing & Localization Teams** | Country-specific format preferences, seasonal addition peaks | Campaign timing, localized catalog promotion |
| **Data Analytics & Engineering Team** | Data quality, reproducible pipeline, JSON contract reliability | Pipeline maintainability, schema governance |
| **Executive Management** | High-level KPIs, multi-year growth trajectory, strategic summary | Annual content investment strategy |

---

## 8. Functional Requirements

- **FR-01:** `data_loading.py` must ingest `netflix_movies.csv`, log shape, column names, data types, and missing-value counts.
- **FR-02:** `data_cleaning.py` must standardize string columns, deduplicate records, impute/flag missing metadata (`director`, `cast`, `country`, `rating`, `date_added`), and parse `date_added` into datetime format.
- **FR-03:** `feature_engineering.py` must extract temporal features (`year_added`, `month_added`, `month_name`), split numeric `duration` into movie minutes vs. TV seasons, derive `primary_country` and `primary_genre`, and calculate `catalog_lag_years` (`year_added - release_year`).
- **FR-04:** `eda.py` must compute KPI totals, year-over-year growth, top countries/genres/directors/actors, rating breakdowns, and duration distributions.
- **FR-05:** `visualization.py` must generate labeled, theme-consistent PNG charts covering all core business questions.
- **FR-06:** `export_data.py` must produce `cleaned_netflix.csv` and `dashboard_data.json` containing both summary KPIs and filter-ready title records/aggregations.
- **FR-07:** The web dashboard (`frontend/index.html`) must dynamically render KPI cards and multiple interactive charts that update cleanly when filters (Type, Country, Genre, Rating, Release/Added Year range) or search queries change.

---

## 9. Non-Functional Requirements

- **NFR-01 (Reproducibility):** Running the backend pipeline sequentially produces deterministic outputs from the raw CSV without manual intervention.
- **NFR-02 (Performance):** Backend processing completes within seconds on the catalog dataset; the frontend dashboard loads and filters smoothly in modern desktop and mobile browsers without backend server dependencies (when served over HTTP).
- **NFR-03 (Maintainability):** Python code is modularized by single responsibility (`data_loading`, `data_cleaning`, `feature_engineering`, `eda`, `visualization`, `export_data`) with clear docstrings and function documentation.
- **NFR-04 (Usability & Aesthetics):** The dashboard uses a clean, accessible Netflix-inspired dark/high-contrast visual theme, legible typography, tooltips, and responsive grid layouts.
- **NFR-05 (Data Integrity):** Raw `netflix_movies.csv` remains read-only; all transformations write exclusively to `backend/output/` and `backend/visualizations/`.

---

## 10. Expected Business Outcomes

1. **Data-Backed Content Mix Decisions:** Clear visibility into the historical shift between Movies and TV Shows across years and geographies.
2. **Targeted Regional Expansion:** Identification of high-output vs. emerging production countries to inform localization and co-production deals.
3. **Balanced Genre & Audience Portfolio:** Recognition of over-saturated vs. underrepresented genres and maturity rating tiers.
4. **Faster Executive Reporting:** Reduction in ad-hoc manual spreadsheet analysis via reusable Python scripts and a self-service interactive dashboard.
5. **Audit-Ready Analytical Documentation:** Complete traceability from business question to Python transformation to final visualization.
