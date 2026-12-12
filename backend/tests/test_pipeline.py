"""Milestone 7: Automated Backend, Frontend Contract, and Integration Validation Suite."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_SRC = PROJECT_ROOT / "backend" / "src"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

sys.path.insert(0, str(BACKEND_SRC))

from data_cleaning import clean_dataset
from data_loading import EXPECTED_COLUMNS, load_dataset, verify_csv_structure
from eda import run_eda
from export_data import run_full_pipeline
from feature_engineering import engineer_features

FIXTURE_CSV = """show_id,type,title,director,cast,country,date_added,release_year,rating,duration,listed_in,description
s1,movie,  Sample Film One  ,Director Alpha,"Actor A, Actor B",United States,"September 25, 2021",2020,PG-13,90 min,"Dramas, Comedies",First film description.
s2,TV Show,Sample Series One,,"Actor B, Actor C","United Kingdom, United States","October 1, 2021",2021,TV-MA,2 Seasons,"International TV Shows, TV Dramas",Series description.
s3,TV Show,Sample Series Two,Director Beta,,India,"January 15, 2020",2019,tv-14,1 Season,"International TV Shows, Crime TV Shows",Another series.
s4,Movie,Sample Film Two,Director Alpha,Actor D,"Canada, France","March 10, 2021",2021,74 min,,Documentaries,Shifted rating duration test.
s4,Movie,Sample Film Two,Director Alpha,Actor D,"Canada, France","March 10, 2021",2021,74 min,,Documentaries,Duplicate show_id test.
s5,Movie,Sample Film Three,,, ,"Invalid Date",1800,BAD_RATING,120 min,Action & Adventure,Invalid release year & rating test.
"""


class TestBackendPipeline(unittest.TestCase):
    """Backend unit and pipeline tests covering Milestone 7 requirements."""

    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp_dir.name)
        self.csv_path = self.tmp_path / "netflix_movies.csv"
        self.csv_path.write_text(FIXTURE_CSV, encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_dataset_loading_and_structure(self) -> None:
        """1. Dataset loading & CSV structural validation test."""
        structure = verify_csv_structure(self.csv_path)
        self.assertEqual(structure["header"], EXPECTED_COLUMNS)
        self.assertEqual(structure["malformed_row_count"], 0)
        self.assertEqual(structure["raw_data_rows"], 6)

        df, overview = load_dataset(self.csv_path, display_summary=False)
        self.assertEqual(df.shape, (6, 12))
        self.assertEqual(overview["duplicate_show_ids"], 1)

        with self.assertRaises(FileNotFoundError):
            load_dataset(self.tmp_path / "does_not_exist.csv", display_summary=False)

    def test_cleaning_missing_duplicates_and_dtypes(self) -> None:
        """2-5. Data cleaning, missing values, duplicates, and dtype validation."""
        raw_df, _ = load_dataset(self.csv_path, display_summary=False)
        cleaned_df, log = clean_dataset(raw_df)

        # Duplicate validation
        self.assertEqual(log["initial_rows"], 6)
        self.assertEqual(log["final_rows"], 5)
        self.assertEqual(log["duplicate_show_ids_removed"], 1)

        # Whitespace & type normalization
        self.assertEqual(cleaned_df.loc[cleaned_df["show_id"] == "s1", "title"].iloc[0], "Sample Film One")
        self.assertEqual(cleaned_df.loc[cleaned_df["show_id"] == "s1", "type"].iloc[0], "Movie")

        # Missing value imputation for director, cast, country
        s5_row = cleaned_df.loc[cleaned_df["show_id"] == "s5"].iloc[0]
        self.assertEqual(s5_row["director"], "Unknown")
        self.assertEqual(s5_row["cast"], "Unknown")
        self.assertEqual(s5_row["country"], "Unknown")

        # Shifted duration recovered from rating (after duplicate s4 removal, 1 row remains)
        s4_row = cleaned_df.loc[cleaned_df["show_id"] == "s4"].iloc[0]
        self.assertEqual(s4_row["duration"], "74 min")
        self.assertEqual(s4_row["rating"], "Not Rated")
        self.assertEqual(log["shifted_duration_from_rating_fixed"], 1)

        self.assertEqual(s5_row["rating"], "Not Rated")
        self.assertTrue(pd.isna(s5_row["release_year"]))
        self.assertTrue(pd.isna(s5_row["date_added"]))
        self.assertEqual(log["invalid_release_years_nulled"], 1)

        # Dtype validation
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(cleaned_df["date_added"]))
        self.assertEqual(str(cleaned_df["release_year"].dtype), "Int64")
        self.assertEqual(str(cleaned_df["movie_duration_min"].dtype), "Int64")
        self.assertEqual(str(cleaned_df["tv_seasons"].dtype), "Int64")

    def test_feature_engineering_and_aggregations(self) -> None:
        """6. Feature engineering gating and EDA aggregation validation."""
        raw_df, _ = load_dataset(self.csv_path, display_summary=False)
        cleaned_df, _ = clean_dataset(raw_df)
        featured_df = engineer_features(cleaned_df)

        # Unknown primary_country must stay NA when source country is Unknown
        s5 = featured_df.loc[featured_df["show_id"] == "s5"].iloc[0]
        self.assertTrue(pd.isna(s5["primary_country"]))
        self.assertTrue(pd.isna(s5["content_year"]))

        eda = run_eda(featured_df)
        kpis = eda["kpis"]
        self.assertEqual(kpis["total_titles"], 5)
        self.assertEqual(kpis["movies_count"], 3)
        self.assertEqual(kpis["tv_shows_count"], 2)
        self.assertEqual(kpis["top_country"], "United States")
        self.assertEqual(kpis["peak_addition_year"], 2021)
        self.assertEqual(eda["movie_duration_stats"]["count"], 3)

    def test_exports_and_report_generation(self) -> None:
        """7. Export validation (CSV, JSON, PNG visualizations, Dataset Doc, Final Report)."""
        out_dir = self.tmp_path / "output"
        viz_dir = self.tmp_path / "visualizations"
        doc_path = self.tmp_path / "Dataset_Analysis.md"
        report_path = self.tmp_path / "Netflix_Data_Analysis_Report.md"

        result = run_full_pipeline(
            data_path=self.csv_path,
            output_dir=out_dir,
            viz_dir=viz_dir,
            doc_path=doc_path,
            report_path=report_path,
            display_summary=False,
        )

        self.assertTrue(Path(result["cleaned_csv"]).exists())
        self.assertTrue(Path(result["dashboard_json"]).exists())
        self.assertTrue(Path(result["dataset_analysis_doc"]).exists())
        self.assertTrue(Path(result["final_report"]).exists())
        self.assertEqual(len(result["visualizations"]), 13)
        for img_path in result["visualizations"]:
            self.assertGreater(Path(img_path).stat().st_size, 1000)

        payload = json.loads(Path(result["dashboard_json"]).read_text(encoding="utf-8"))
        for required_key in ("metadata", "kpis", "aggregations", "filter_options", "records"):
            self.assertIn(required_key, payload)
        self.assertEqual(len(payload["records"]), 5)

        expected_record_keys = {
            "show_id",
            "title",
            "type",
            "director",
            "primary_country",
            "countries",
            "primary_genre",
            "genres",
            "release_year",
            "content_year",
            "content_month",
            "rating",
            "duration",
            "duration_value",
            "duration_unit",
        }
        for rec in payload["records"]:
            self.assertTrue(expected_record_keys.issubset(rec.keys()))
            self.assertIsInstance(rec["countries"], list)
            self.assertIsInstance(rec["genres"], list)


class TestFrontendAndIntegrationContracts(unittest.TestCase):
    """Verify frontend HTML/CSS/JS asset links, DOM IDs, and JSON connectivity contract."""

    def test_html_contains_all_js_referenced_ids(self) -> None:
        """Ensure every getElementById() target in frontend/js/*.js exists in index.html."""
        html_text = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
        html_ids = set(re.findall(r'id=["\']([^"\']+)["\']', html_text))

        js_files = [
            FRONTEND_DIR / "js" / "filters.js",
            FRONTEND_DIR / "js" / "charts.js",
            FRONTEND_DIR / "js" / "dashboard.js",
        ]
        referenced_ids: set[str] = set()
        for js_file in js_files:
            js_text = js_file.read_text(encoding="utf-8")
            referenced_ids.update(re.findall(r'getElementById\(["\']([^"\']+)["\']\)', js_text))

        # Charts pass canvasId strings directly to upsertChart("chart-...")
        charts_js = (FRONTEND_DIR / "js" / "charts.js").read_text(encoding="utf-8")
        referenced_ids.update(re.findall(r'upsertChart\(["\']([^"\']+)["\']', charts_js))

        missing_ids = referenced_ids - html_ids
        self.assertEqual(missing_ids, set(), f"Missing DOM IDs in index.html: {missing_ids}")

    def test_frontend_local_assets_and_connectivity_contract(self) -> None:
        """Verify local CSS/JS asset references in index.html exist and DATA_URL matches output path."""
        html_text = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
        local_refs = re.findall(r'(?:href|src)=["\']((?:css|js)/[^"\']+)["\']', html_text)
        self.assertIn("css/style.css", local_refs)
        self.assertIn("js/filters.js", local_refs)
        self.assertIn("js/charts.js", local_refs)
        self.assertIn("js/dashboard.js", local_refs)

        for rel_path in local_refs:
            asset_file = FRONTEND_DIR / rel_path
            self.assertTrue(asset_file.exists(), f"Referenced asset missing: {asset_file}")
            self.assertGreater(asset_file.stat().st_size, 100)

        dashboard_js = (FRONTEND_DIR / "js" / "dashboard.js").read_text(encoding="utf-8")
        self.assertIn("../backend/output/dashboard_data.json", dashboard_js)
        self.assertIn("./assets/dashboard_data.json", dashboard_js)


if __name__ == "__main__":
    unittest.main(verbosity=2)
