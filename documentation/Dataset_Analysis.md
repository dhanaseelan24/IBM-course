# Dataset Analysis Document (Milestone 2)

## 1. Dataset Overview
- **Dataset Name:** `netflix_movies.csv`
- **Verified File Path:** `C:\Users\Admin\Desktop\IBM VC code\backend\data\netflix_movies.csv`
- **Encoding Detected:** `utf-8-sig`
- **Original Dataset Shape:** `8,807` rows × `12` columns
- **Malformed CSV Rows (column-count mismatch):** `0`
- **Duplicate Full Rows:** `0`
- **Duplicate `show_id` Values:** `0`

## 2. Column Inventory, Data Types & Missing Values

| Column | Raw Dtype | Missing Count | Missing (%) | Role |
| :--- | :--- | ---: | ---: | :--- |
| `show_id` | `str` | 0 | 0.0% | Categorical / Text |
| `type` | `str` | 0 | 0.0% | Categorical / Text |
| `title` | `str` | 0 | 0.0% | Categorical / Text |
| `director` | `str` | 2,634 | 29.91% | Categorical / Text |
| `cast` | `str` | 825 | 9.37% | Categorical / Text |
| `country` | `str` | 831 | 9.44% | Categorical / Text |
| `date_added` | `str` | 10 | 0.11% | Categorical / Text |
| `release_year` | `str` | 0 | 0.0% | Numerical |
| `rating` | `str` | 4 | 0.05% | Categorical / Text |
| `duration` | `str` | 3 | 0.03% | Categorical / Text |
| `listed_in` | `str` | 0 | 0.0% | Categorical / Text |
| `description` | `str` | 0 | 0.0% | Categorical / Text |

## 3. Categorical vs Numerical Columns
- **Numerical Columns (Raw / Parseable):** `release_year` *(Note: `duration` is stored as mixed string e.g. `90 min` / `2 Seasons` and parsed into `duration_value` during cleaning.)*
- **Categorical & Text Columns:** `show_id`, `type`, `title`, `director`, `cast`, `country`, `date_added`, `rating`, `duration`, `listed_in`, `description`

## 4. Inconsistent & Data-Quality Findings
- **Leading/Trailing Whitespace Columns:** {'title': 1, 'date_added': 88}
- **Duration strings misplaced in `rating`:** `3`
- **Invalid/Unrecognized Ratings Mapped to `Not Rated`:** `None`
- **Invalid `release_year` Values:** `0`
- **Unparsed or Missing `date_added` Rows:** `10`

## 5. Cleaning Decisions & Audit Summary
- Preserved raw `backend/data/netflix_movies.csv` untouched.
- Imputed missing categorical attributions with `'Unknown'`: `{'director': 2634, 'cast': 825, 'country': 831}`.
- Parsed `date_added` to `datetime64[ns]` without deleting rows missing dates.
- Split `duration` into numeric `duration_value` and standardized `duration_unit` (`min` vs `Seasons`), plus separate `movie_duration_min` and `tv_seasons`.