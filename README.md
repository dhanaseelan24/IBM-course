# Netflix Data Analysis & Interactive OTT Dashboard

An end-to-end **Netflix Data Analysis** project built with **Python, Pandas, NumPy, Matplotlib, Seaborn, HTML, CSS, and JavaScript (Chart.js)**. It transforms raw catalog metadata (`netflix_movies.csv`) into cleaned datasets, publication-grade static visualizations, an interactive web-based dashboard, and a data-driven executive analysis report.

---

## Project Structure

- `Business/` — Business Requirement Document (`Business_Requirement_Document.md`), Business Problems (`Business_Problems.md`), and Business Questions (`Business_Questions.md`).
- `backend/data/` — Input raw dataset (`netflix_movies.csv`).
- `backend/src/` — Modular Python pipeline (`data_loading.py`, `data_cleaning.py`, `feature_engineering.py`, `eda.py`, `visualization.py`, `generate_report.py`, `export_data.py`).
- `backend/output/` — Generated `cleaned_netflix.csv` and `dashboard_data.json`.
- `backend/visualizations/` — Generated 300-DPI Matplotlib/Seaborn PNG charts.
- `frontend/` — Netflix-inspired dark-theme interactive dashboard (`index.html`, `css/style.css`, `js/filters.js`, `js/charts.js`, `js/dashboard.js`).
- `documentation/` — Technical documentation (`System_Architecture.md`, `Function_Documentation.md`, `Data_Flow_Documentation.md`, `Data_Connectivity.md`, `Project_Structure.md`, and generated `Dataset_Analysis.md`).
- `report/` — Data-driven final project report (`Netflix_Data_Analysis_Report.md`).

---

## Quick Start

### 1. Place the Dataset
Copy `netflix_movies.csv` into:
```text
backend/data/netflix_movies.csv
```

### 2. Install Python Dependencies (if not already installed)
```powershell
pip install -r requirements.txt
```

### 3. Run the End-to-End Backend Pipeline
```powershell
python backend/src/export_data.py
```
This automatically executes:
- CSV structural verification & dataset profiling (`documentation/Dataset_Analysis.md`)
- Cleaning, feature engineering & EDA (`backend/output/cleaned_netflix.csv`, `backend/output/dashboard_data.json`)
- Static Matplotlib/Seaborn chart generation (`backend/visualizations/*.png`)
- Final analytical report generation (`report/Netflix_Data_Analysis_Report.md`)

### 4. Launch the Interactive Dashboard
Serve the workspace root over HTTP so `frontend/index.html` can fetch `backend/output/dashboard_data.json`:
```powershell
python -m http.server 8000
```
Then open:
```text
http://localhost:8000/frontend/index.html
```
