# Business Questions Specification

**Project:** Netflix Content Catalog Analysis  
**Dataset:** `netflix_movies.csv`  
**Standard Dataset Schema Expected:** `show_id`, `type`, `title`, `director`, `cast`, `country`, `date_added`, `release_year`, `rating`, `duration`, `listed_in`, `description`

---

## Business Questions Matrix

| ID | Business Question | Analytical Objective | Required Dataset Columns | Expected Visualization(s) |
| :--- | :--- | :--- | :--- | :--- |
| **BQ-01** | What is the distribution of Movies and TV Shows? | Quantify catalog format mix (counts & percentages) to assess single-view vs. episodic balance. | `show_id`, `type` | Donut / Pie Chart & Horizontal Bar Chart with share percentages |
| **BQ-02** | Which countries contribute the most content? | Identify top content-producing nations (accounting for multi-country co-productions) to measure geographic concentration. | `show_id`, `country` | Horizontal Bar Chart (Top 10/15 Countries) |
| **BQ-03** | Which genres are most popular in the catalogue? | Rank the most frequent genre tags (`listed_in`) to understand core content pillars and saturation. | `show_id`, `listed_in` | Horizontal Bar Chart (Top 15 Genres) |
| **BQ-04** | How has Netflix content grown over the years? | Track annual content additions and historical release-year trends, segmented by Movies vs. TV Shows. | `show_id`, `type`, `date_added`, `release_year` | Multi-Line / Stacked Area Chart (`year_added` by `type`) |
| **BQ-05** | Which year had the highest content additions? | Pinpoint peak acquisition years and analyze monthly seasonality of content drops. | `show_id`, `date_added`, `type` | Annotated Vertical Bar Chart (`year_added`) & Monthly Heatmap / Bar Chart (`month_added`) |
| **BQ-06** | What is the distribution of content ratings? | Evaluate audience maturity mix (adult, teen, kids/family) overall and across Movies vs. TV Shows. | `show_id`, `rating`, `type` | Grouped / Stacked Bar Chart (`rating` by `type`) |
| **BQ-07** | Which directors have the most titles? | Identify top prolific directors contributing the highest number of catalog titles. | `show_id`, `director`, `type` | Horizontal Bar Chart (Top 10/15 Directors, excluding Unknown) |
| **BQ-08** | Which actors appear frequently? | Surface the most recurring cast members to highlight regional star concentrations and frequent collaborators. | `show_id`, `cast`, `country` | Horizontal Bar Chart (Top 15 Actors, excluding Unknown) |
| **BQ-09** | What is the distribution of movie durations? | Analyze movie runtime spread (mean, median, outliers, and duration tiers) and TV Show season counts. | `show_id`, `type`, `duration` | Histogram + KDE Curve (Movie Minutes) & Bar Chart (TV Show Seasons) |
| **BQ-10** | Which countries produce more TV Shows? | Identify leading markets specifically for serialized TV content and compare Movie vs. TV Show ratios per country. | `show_id`, `country`, `type` | Stacked / Grouped Horizontal Bar Chart (Top Countries: Movies vs. TV Shows) |
| **BQ-11** | What are the most common content categories? | Examine top full category combinations (`listed_in`) and format-specific category leaders. | `show_id`, `listed_in`, `type` | Top Category Combinations Bar Chart / Treemap |
| **BQ-12** | How does Netflix's catalogue differ between Movies and TV Shows? | Contrast Movies vs. TV Shows across release lag, ratings, top countries, and genre mix. | `show_id`, `type`, `release_year`, `date_added`, `rating`, `country`, `listed_in`, `duration` | Multi-Panel Comparison (Box/Violin Plot of `release_year` & Catalog Lag, Grouped Ratings & Top Genres) |

---

## Detailed Question Breakdown

### BQ-01: Distribution of Movies and TV Shows
- **Objective:** Determine exact counts and proportions of `Movie` vs. `TV Show` titles.
- **Columns:** `show_id`, `type`
- **Metric(s):** Total count, `% share` of catalog.
- **Expected Visualization:** Donut chart showing percentage split paired with KPI summary cards.

### BQ-02: Top Content-Contributing Countries
- **Objective:** Rank countries by number of titles produced (splitting comma-separated `country` entries so co-productions are fairly counted, while also tracking `primary_country`).
- **Columns:** `show_id`, `country`
- **Metric(s):** Title count per country, `% share` of attributed titles.
- **Expected Visualization:** Top 10/15 horizontal bar chart sorted descending.

### BQ-03: Most Popular Genres in the Catalogue
- **Objective:** Split multi-valued `listed_in` tags and rank individual genres by frequency.
- **Columns:** `show_id`, `listed_in`
- **Metric(s):** Genre occurrence count and `%` of titles carrying each genre.
- **Expected Visualization:** Top 15 horizontal bar chart.

### BQ-04: Content Growth Over the Years
- **Objective:** Measure annual growth in catalog additions (`year_added`) and compare with `release_year` trends for Movies vs. TV Shows.
- **Columns:** `show_id`, `type`, `date_added`, `release_year`
- **Metric(s):** Yearly additions, cumulative catalog growth, Year-over-Year (YoY) percentage change.
- **Expected Visualization:** Dual-series line/area chart (`Movie` vs. `TV Show` additions by `year_added`).

### BQ-05: Peak Content Addition Year & Seasonality
- **Objective:** Identify the single year with maximum additions and check which calendar months see the heaviest launches.
- **Columns:** `show_id`, `date_added`, `type`
- **Metric(s):** Count per `year_added`, count per `month_added`, Year × Month matrix.
- **Expected Visualization:** Highlighted bar chart for `year_added` + Month-by-Year heatmap.

### BQ-06: Content Rating Distribution
- **Objective:** Profile catalog age-appropriateness (`TV-MA`, `TV-14`, `TV-PG`, `R`, `PG-13`, `TV-Y7`, `TV-Y`, `PG`, `G`, etc.).
- **Columns:** `show_id`, `rating`, `type`
- **Metric(s):** Title count and share per rating, split by `type`.
- **Expected Visualization:** Grouped bar chart comparing `Movie` vs. `TV Show` across ratings.

### BQ-07: Most Prolific Directors
- **Objective:** Identify directors with the highest number of distinct titles in the catalog (filtering out missing/`Unknown` entries).
- **Columns:** `show_id`, `director`, `type`
- **Metric(s):** Title count per `director`.
- **Expected Visualization:** Horizontal bar chart of Top 10 directors.

### BQ-08: Most Frequent Actors
- **Objective:** Identify cast members appearing across the highest number of titles (filtering out missing/`Unknown` entries).
- **Columns:** `show_id`, `cast`, `country`
- **Metric(s):** Appearance count per actor.
- **Expected Visualization:** Horizontal bar chart of Top 15 actors.

### BQ-09: Distribution of Movie Durations (and TV Seasons)
- **Objective:** Understand typical movie lengths in minutes (descriptive statistics + histogram) and TV Show season counts (`1 Season`, `2 Seasons`, etc.).
- **Columns:** `show_id`, `type`, `duration`
- **Metric(s):** Mean, median, min, max, IQR of movie minutes; frequency of season counts.
- **Expected Visualization:** Histogram with KDE overlay for movie durations; bar chart for TV season counts.

### BQ-10: Countries Producing More TV Shows
- **Objective:** Rank countries by `TV Show` output and compare their `TV Show` vs. `Movie` ratio.
- **Columns:** `show_id`, `country`, `type`
- **Metric(s):** `TV Show` count per country, `TV Show %` of country output.
- **Expected Visualization:** Stacked horizontal bar chart of Top 10 countries split by `Movie` and `TV Show`, plus a dedicated Top TV Show Producers chart.

### BQ-11: Most Common Content Categories
- **Objective:** Evaluate both exact multi-genre combinations in `listed_in` and top categories separately for Movies vs. TV Shows.
- **Columns:** `show_id`, `listed_in`, `type`
- **Metric(s):** Frequency of exact `listed_in` strings and format-specific genre ranks.
- **Expected Visualization:** Top 10 category combinations horizontal bar chart + Movie vs. TV genre comparison.

### BQ-12: Movies vs. TV Shows Structural Comparison
- **Objective:** Provide a holistic comparison between Movies and TV Shows across `catalog_lag_years` (`year_added - release_year`), `release_year` distributions, ratings, and top markets.
- **Columns:** `show_id`, `type`, `release_year`, `date_added`, `rating`, `country`, `listed_in`, `duration`
- **Metric(s):** Median release year, median catalog lag, rating shares, top countries & genres per format.
- **Expected Visualization:** Multi-panel comparative dashboard / boxplot of catalog lag & release year by `type`.
