# Business Problems Analysis

**Project:** Netflix Content Catalog Analysis  
**Dataset:** `netflix_movies.csv`  
**Domain:** Entertainment & Media (OTT Streaming Services)  

---

## Overview

OTT streaming platforms compete on catalog depth, diversity, freshness, and regional relevance. Without systematic analysis of catalog metadata, content strategists risk over-investing in saturated genres, missing regional format preferences, or misaligning content acquisition timelines. Below are the core business problems investigated using the Netflix dataset, along with their strategic relevance and analytical approach.

---

## Identified Business Problems

### BP-01: Content Format Balance (Movies vs. TV Shows)
- **Problem Statement:** What is the distribution of Movies and TV Shows in the Netflix catalog?
- **Business Context:** Movies provide quick, single-session engagement and strong acquisition hooks, while TV Shows drive multi-week binge retention and lower subscriber churn. Understanding the catalog split informs licensing vs. series commissioning budgets.
- **Analytical Focus:** Count and percentage share of `type` (`Movie` vs. `TV Show`), plus shifts in that ratio over `year_added`.

### BP-02: Geographic Content Concentration
- **Problem Statement:** Which countries contribute the most content to the catalog?
- **Business Context:** Heavy dependence on a single market (e.g., the United States) can limit international subscriber growth and create licensing vulnerability. Identifying top contributors and emerging international hubs guides regional acquisition and dubbing/subtitling budgets.
- **Analytical Focus:** Exploded `country` frequency analysis (handling multi-country co-productions) and primary-country ranking.

### BP-03: Genre & Category Dominance
- **Problem Statement:** Which genres are most popular and prevalent in the catalog?
- **Business Context:** Over-saturation in certain genres (e.g., International Movies, Dramas) may lead to diminishing returns, while underserved categories represent differentiation opportunities.
- **Analytical Focus:** Parsing multi-label `listed_in` categories to rank top individual genres and genre combinations.

### BP-04: Multi-Year Catalog Growth Trajectory
- **Problem Statement:** How has Netflix content grown over the years?
- **Business Context:** Tracking year-over-year additions reveals expansion phases, strategic pivots (e.g., shift toward original series), and potential slowdowns caused by studio pullbacks or production disruptions.
- **Analytical Focus:** Time-series aggregation by `year_added` and `release_year`, segmented by `type`.

### BP-05: Peak Content Addition & Acquisition Timing
- **Problem Statement:** Which year (and month) had the highest content additions?
- **Business Context:** Identifying peak addition periods helps marketing and infrastructure teams anticipate high-volume release windows and plan subscriber acquisition campaigns around seasonal spikes.
- **Analytical Focus:** Ranking `year_added` totals and examining `month_added` seasonality.

### BP-06: Audience Maturity & Content Rating Mix
- **Problem Statement:** What is the distribution of content ratings across the catalog?
- **Business Context:** A platform's rating profile (`TV-MA`, `TV-14`, `PG-13`, `R`, `TV-Y`, etc.) reflects whether its positioning skews toward mature adults, teens, or family households. Gaps in family/kids programming can impact household subscription retention.
- **Analytical Focus:** Frequency distribution of `rating`, cross-tabulated by `type`.

### BP-07: Prolific Directors & Creative Partnerships
- **Problem Statement:** Which directors have the most titles on Netflix?
- **Business Context:** Identifying repeat directors highlights established creative partnerships, prolific regional filmmakers, or stand-up/documentary specialists who reliably supply catalog volume.
- **Analytical Focus:** Exploded `director` ranking (excluding missing/unknown attributions) with title counts and primary genres.

### BP-08: Frequent Cast & Star Power Concentration
- **Problem Statement:** Which actors appear most frequently in the catalog?
- **Business Context:** High-frequency actors—especially across regional cinema (e.g., Bollywood, Nollywood, Korean drama, or voice actors in animation)—help identify star clusters that drive regional viewer affinity.
- **Analytical Focus:** Exploded `cast` frequency analysis segmented by top markets/genres.

### BP-09: Movie Runtime & Viewing Session Profiles
- **Problem Statement:** What is the distribution of movie durations?
- **Business Context:** Understanding typical movie lengths (short films < 60 min, standard features 80–120 min, epics > 120 min) informs UX categorization (e.g., "90-Minute Movies") and helps align acquisitions with viewer attention spans.
- **Analytical Focus:** Numeric extraction of `duration` (minutes) for `Movie` titles, summary statistics (mean, median, IQR), and histogram/bucket distribution.

### BP-10: Regional Specialization in TV Shows vs. Movies
- **Problem Statement:** Which countries produce more TV Shows (both in absolute volume and relative share)?
- **Business Context:** Certain territories (e.g., South Korea, Japan, UK) punch above their weight in serialized TV/anime relative to feature films. Recognizing regional format strengths optimizes localized commissioning.
- **Analytical Focus:** Country × `type` cross-tabulation showing top TV Show producers and TV-Show share per country.

### BP-11: Most Common Content Categories & Co-Occurrence
- **Problem Statement:** What are the most common content categories (`listed_in`), and how do they pair together?
- **Business Context:** Netflix tags titles with multi-genre labels (e.g., `Dramas, International Movies`). Analyzing individual tags and top tag combinations helps refine taxonomy and recommendation clustering.
- **Analytical Focus:** Frequency of both full `listed_in` strings and split individual category tags, segmented by Movies vs. TV Shows.

### BP-12: Structural Differences Between Movies and TV Shows
- **Problem Statement:** How does Netflix's catalog differ between Movies and TV Shows across ratings, genres, release years, and countries?
- **Business Context:** Treating Movies and TV Shows as a single homogeneous pool hides critical differences in catalog age, maturity ratings, and seasonal release patterns. A side-by-side comparison gives executives format-specific clarity.
- **Analytical Focus:** Comparative profiling of Movies vs. TV Shows across `rating`, `release_year` / `catalog_lag_years`, `year_added`, top `country`, top `listed_in`, and `duration` (minutes vs. seasons).
