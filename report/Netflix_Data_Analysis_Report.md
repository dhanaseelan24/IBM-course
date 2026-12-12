# Netflix Data Analysis — Final Project Report

## Cover Page

| Field | Details |
| :--- | :--- |
| **Project Title** | Netflix Content Catalog & Streaming Strategy Analysis |
| **Dataset** | `netflix_movies.csv` |
| **Business Domain** | Entertainment and Media (OTT Streaming Services) |
| **Technology Stack** | Python, Pandas, NumPy, Matplotlib, Seaborn, HTML, CSS, JavaScript (Chart.js) |
| **Report Generated** | 2026-12-10 08:51 UTC |

---

## 1. Executive Summary

This report presents an end-to-end analytical study of the Netflix catalog (`8,807` cleaned titles across `28` analytical attributes). Movies represent **69.62%** (6,131 titles) of the catalog while TV Shows account for **30.38%** (2,676 titles). Content spans **122** countries and **42** distinct genre tags, led by **United States** (3,690 titles) and **International Movies** (2,752 titles). Catalog additions peaked in **2019** (2,016 additions), with **TV-MA** as the single largest maturity rating (3,207 titles).

## 2. Business Introduction

Over-The-Top (OTT) streaming platforms compete on catalog breadth, regional relevance, and format balance. Evaluating catalog metadata systematically allows content acquisition, originals commissioning, and regional marketing teams to move beyond intuition and base programming decisions on verified historical patterns.

## 3. Business Problems

- **Format Balance:** Assessing the split between Movies (acquisition hooks) and TV Shows (long-term retention).
- **Geographic Concentration:** Quantifying reliance on top content markets vs. international expansion hubs.
- **Genre & Rating Mix:** Identifying dominant genres and maturity tiers across adult, teen, and family segments.
- **Addition Cadence & Runtime Standards:** Understanding peak release years, monthly seasonality, movie runtimes, and series season depth.

## 4. Business Requirements

1. Reproducible Python ingestion, cleaning, and feature-engineering pipeline (`backend/src/`).
2. Multi-dimensional exploratory analysis across 15 business dimensions (`eda.py`).
3. High-resolution static reporting charts (`backend/visualizations/`) and clean CSV/JSON exports (`backend/output/`).
4. Interactive web-based dashboard (`frontend/`) with dynamic cross-filtering and searchable Dataset Explorer.

## 5. Project Objectives

- Preserve raw data integrity while documenting every cleaning transformation.
- Quantify catalog growth, regional output, genre prevalence, and talent concentration.
- Deliver transparent, data-grounded insights without hardcoded metrics.

## 6. Dataset Description & Dimensions

- **Raw CSV Dimensions:** `8,807` rows × `12` columns (`encoding=utf-8-sig`)
- **Cleaned & Enriched Dimensions:** `8,807` rows × `28` columns
- **Release Year Span:** `1925` to `2021`

## 7. Column Descriptions

| Column | Raw Dtype | Cleaned Dtype | Description |
| :--- | :--- | :--- | :--- |
| `show_id` | `str` | `string` | Unique identifier for each catalog title |
| `type` | `str` | `string` | Content format (`Movie` or `TV Show`) |
| `title` | `str` | `string` | Title name of the movie or series |
| `director` | `str` | `string` | Director(s) credited (`Unknown` if missing) |
| `cast` | `str` | `string` | Actors featured in the title (`Unknown` if missing) |
| `country` | `str` | `string` | Production country or countries (`Unknown` if missing) |
| `date_added` | `str` | `datetime64[us]` | Date the title was added to Netflix |
| `release_year` | `str` | `Int64` | Original theatrical or broadcast release year |
| `rating` | `str` | `string` | Audience maturity rating (e.g., `TV-MA`, `TV-14`, `PG-13`) |
| `duration` | `str` | `string` | Runtime in minutes (`Movie`) or seasons (`TV Show`) |
| `listed_in` | `str` | `string` | Comma-separated genre/category tags |
| `description` | `str` | `string` | Short synopsis of the title |

## 8. Data Preprocessing, Missing Value & Duplicate Analysis

- **Exact Duplicate Rows Removed:** `0`
- **Duplicate `show_id` Entries Removed:** `0`
- **Shifted Durations Recovered from `rating`:** `3`
- **Invalid `release_year` Values Nulled:** `0`
- **Missing/Unparsed `date_added` Rows Preserved (`NaT`):** `10`
- **Imputed `'Unknown'` Counts:** `{'director': 2634, 'cast': 825, 'country': 831}`

### Before-and-After Missing Value Comparison

| Column | Missing Before | % Before | Missing After | % After |
| :--- | ---: | ---: | ---: | ---: |
| `show_id` | 0 | 0.0% | 0 | 0.0% |
| `type` | 0 | 0.0% | 0 | 0.0% |
| `title` | 0 | 0.0% | 0 | 0.0% |
| `director` | 2,634 | 29.91% | 0 | 0.0% |
| `cast` | 825 | 9.37% | 0 | 0.0% |
| `country` | 831 | 9.44% | 0 | 0.0% |
| `date_added` | 10 | 0.11% | 10 | 0.11% |
| `release_year` | 0 | 0.0% | 0 | 0.0% |
| `rating` | 4 | 0.05% | 0 | 0.0% |
| `duration` | 3 | 0.03% | 0 | 0.0% |
| `listed_in` | 0 | 0.0% | 0 | 0.0% |
| `description` | 0 | 0.0% | 0 | 0.0% |

## 9. Feature Engineering

Valid-data-gated features created in `feature_engineering.py`:

- `content_year` & `content_month` / `content_month_name` (populated for `8,797` rows with valid `date_added`)
- `duration_value` & `duration_unit` (populated for `8,807` rows with valid `duration`)
- `content_type` (`8,807` valid rows)
- `primary_country` (`7,976` attributed rows) & `primary_genre` (`8,807` attributed rows)
- `catalog_lag_years` (`8,783` rows) & `movie_duration_bucket` (`6,131` movies)

## 10. Exploratory Data Analysis (Numerical Results)

### Movies vs TV Shows
| Content Type | Count |
| :--- | ---: |
| Movie | 6,131 |
| TV Show | 2,676 |

### Top 10 Content-Contributing Countries
| Country | Count |
| :--- | ---: |
| United States | 3,690 |
| India | 1,046 |
| United Kingdom | 806 |
| Canada | 445 |
| France | 393 |
| Japan | 318 |
| Spain | 232 |
| South Korea | 231 |
| Germany | 226 |
| Mexico | 169 |

### Top 10 Genres
| Genre | Count |
| :--- | ---: |
| International Movies | 2,752 |
| Dramas | 2,427 |
| Comedies | 1,674 |
| International TV Shows | 1,351 |
| Documentaries | 869 |
| Action & Adventure | 859 |
| TV Dramas | 763 |
| Independent Movies | 756 |
| Children & Family Movies | 641 |
| Romantic Movies | 616 |

### Content Rating Distribution
| Rating | Count |
| :--- | ---: |
| TV-MA | 3,207 |
| TV-14 | 2,160 |
| TV-PG | 863 |
| R | 799 |
| PG-13 | 490 |
| TV-Y7 | 334 |
| TV-Y | 307 |
| PG | 287 |
| TV-G | 220 |
| NR | 80 |
| G | 41 |
| Not Rated | 7 |
| TV-Y7-FV | 6 |
| NC-17 | 3 |
| UR | 3 |

### Top 10 Prolific Directors (Excluding Unknown)
| Director | Count |
| :--- | ---: |
| Rajiv Chilaka | 22 |
| Jan Suter | 21 |
| Raúl Campos | 19 |
| Suhas Kadav | 16 |
| Marcus Raboy | 16 |
| Jay Karas | 15 |
| Cathy Garcia-Molina | 13 |
| Youssef Chahine | 12 |
| Martin Scorsese | 12 |
| Jay Chapman | 12 |

### Top 15 Frequent Cast Members (Excluding Unknown)
| Actor | Count |
| :--- | ---: |
| Anupam Kher | 43 |
| Shah Rukh Khan | 35 |
| Julie Tejwani | 33 |
| Naseeruddin Shah | 32 |
| Takahiro Sakurai | 32 |
| Rupa Bhimani | 31 |
| Akshay Kumar | 30 |
| Om Puri | 30 |
| Yuki Kaji | 29 |
| Amitabh Bachchan | 28 |
| Paresh Rawal | 28 |
| Boman Irani | 27 |
| Rajesh Kava | 26 |
| Vincent Tong | 26 |
| Andrea Libman | 25 |

### Movie Duration Statistics
- **Count:** 6,131 movies
- **Mean:** 99.56 minutes | **Median:** 98.0 minutes | **Std Dev:** 28.29 minutes
- **IQR:** 87.0 – 114.0 minutes (Min: 3 min, Max: 312 min)

### TV Show Season Distribution
| Seasons | Count |
| :--- | ---: |
| 1 Season | 1,793 |
| 2 Seasons | 425 |
| 3 Seasons | 199 |
| 4 Seasons | 95 |
| 5 Seasons | 65 |
| 6 Seasons | 33 |
| 7 Seasons | 23 |
| 8 Seasons | 17 |
| 9 Seasons | 9 |
| 10 Seasons | 7 |

## 11. Data Visualization & Chart Interpretations

### Rating Distribution (Bar Chart)

![Rating Distribution (Bar Chart)](../backend/visualizations/01_rating_distribution_bar.png)

- **Interpretation:** Shows total title counts per maturity rating. `TV-MA` leads the catalog with 3,207 titles.

### Movies vs TV Shows Share (Pie Chart)

![Movies vs TV Shows Share (Pie Chart)](../backend/visualizations/02_content_type_pie.png)

- **Interpretation:** Highlights the format split: Movies account for 6,131 titles (69.62%) compared to 2,676 TV Shows (30.38%).

### Catalog Composition (Donut Chart)

![Catalog Composition (Donut Chart)](../backend/visualizations/03_content_type_donut.png)

- **Interpretation:** Displays the 8,807-title portfolio ratio between feature films and serialized television.

### Yearly Content Additions (Line Chart)

![Yearly Content Additions (Line Chart)](../backend/visualizations/04_yearly_additions_line.png)

- **Interpretation:** Tracks annual additions across Movies, TV Shows, and Total catalog growth, peaking in 2019 with 2,016 additions.

### Movie Duration Distribution (Histogram)

![Movie Duration Distribution (Histogram)](../backend/visualizations/06_movie_duration_histogram.png)

- **Interpretation:** Illustrates movie runtimes across 6,131 films with a mean of 99.56 minutes and median of 98.0 minutes (range 3–312 min).

### Release Year by Content Type (Box Plot)

![Release Year by Content Type (Box Plot)](../backend/visualizations/07_release_year_boxplot.png)

- **Interpretation:** Compares release-year spread and historical depth between Movies and TV Shows.

### Cumulative Catalog Growth (Area Chart)

![Cumulative Catalog Growth (Area Chart)](../backend/visualizations/08_cumulative_growth_area.png)

- **Interpretation:** Visualizes cumulative library expansion over time stacked by Movies and TV Shows.

### Monthly vs Yearly Additions (Heatmap)

![Monthly vs Yearly Additions (Heatmap)](../backend/visualizations/09_monthly_yearly_heatmap.png)

- **Interpretation:** Maps seasonal content drops across calendar months and years; `July` recorded the highest monthly addition volume overall.

### Content Ratings by Type (Count Plot)

![Content Ratings by Type (Count Plot)](../backend/visualizations/10_rating_by_type_countplot.png)

- **Interpretation:** Contrasts maturity rating concentrations separately for Movies and TV Shows.

### Top 10 Countries Split by Type (Stacked Bar Chart)

![Top 10 Countries Split by Type (Stacked Bar Chart)](../backend/visualizations/11_top_countries_type_stacked_bar.png)

- **Interpretation:** Reveals regional specialization between feature films and serialized TV Shows across the top 10 producing nations.

### Top 10 Countries (Horizontal Bar Chart)

![Top 10 Countries (Horizontal Bar Chart)](../backend/visualizations/05_top_10_countries_hbar.png)

- **Interpretation:** `United States` leads global content production with 3,690 attributed titles across 122 total represented countries.

### Top 10 Genres (Horizontal Bar Chart)

![Top 10 Genres (Horizontal Bar Chart)](../backend/visualizations/05b_top_10_genres_hbar.png)

- **Interpretation:** `International Movies` is the most frequent category tag (2,752 titles) across 42 unique genre labels.

### Top 10 Directors (Horizontal Bar Chart)

![Top 10 Directors (Horizontal Bar Chart)](../backend/visualizations/05c_top_10_directors_hbar.png)

- **Interpretation:** Ranks the most prolific attributed directors; `Rajiv Chilaka` leads with 22 titles.

## 12. Key Findings

1. **Movie-Heavy Catalog:** Movies comprise 69.62% of all titles vs. 30.38% TV Shows.
2. **Geographic Concentration:** `United States` leads with 3,690 titles across 122 total countries represented.
3. **Dominant Category & Rating:** `International Movies` (2,752 titles) and `TV-MA` (3,207 titles) anchor the library.
4. **Addition Peak & Seasonality:** Additions peaked in `2019` (2,016 titles), with `July` leading monthly additions.
5. **Runtime & Series Longevity:** Movie runtimes average 99.56 minutes (median 98.0 min), while 67.0% of TV Shows have 1 season.

## 13. Business Insights

- **Retention vs. Acquisition Mix:** While Movies drive breadth, a high share of single-season TV Shows creates renewal/binge-continuation opportunities.
- **International Diversification:** Multi-country co-productions and strong non-US markets highlight the commercial importance of localized content.
- **Mature Audience Skew:** High representation of mature/teen ratings (`TV-MA`, `TV-14`) signals strong adult positioning alongside room for family/kids differentiation.

## 14. Recommendations

1. **Invest in Multi-Season Series Retention:** Expand Season 2+ renewals for high-performing regional series to reduce subscriber churn.
2. **Target Underrepresented Regional Genres:** Pair top international production hubs with underserved niche genres surfaced in cross-filtered dashboard views.
3. **Optimize Release Calendar Around Seasonal Peaks:** Align flagship marketing campaigns with historical addition surges while testing counter-seasonal drops in quieter months.
4. **Standardize Metadata Governance Upstream:** Enforce mandatory `country`, `director`, and `date_added` validation at ingestion to reduce `Unknown` attributions.

## 15. Limitations

- Dataset contains catalog metadata only; it lacks viewership hours, completion rates, subscriber churn, user ratings, and licensing cost figures.
- Missing `director`, `cast`, and `country` attributions limit complete talent/origin coverage for unattributed entries.

## 16. Conclusion

This project delivers a reproducible Python analytics pipeline, publication-grade visualizations, and an interactive web dashboard grounded strictly in verified catalog metrics—equipping OTT stakeholders with self-service visibility across formats, geographies, genres, ratings, and release trends.

## 17. Future Enhancements

1. Integrate IMDb/TMDB audience ratings and box-office/popularity signals.
2. Add an optional FastAPI or Flask REST API layer for larger multi-million-row streaming catalogs.
3. Build NLP/TF-IDF content similarity recommendations using `description` and `listed_in`.