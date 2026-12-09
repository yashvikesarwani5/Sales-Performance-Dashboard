"""Automated unit and integration tests for the Sales Performance ETL pipeline."""

from __future__ import annotations

import json
import unittest

import pandas as pd

from src.clean_data import clean_superstore_data, load_raw_data
from src.config import (
    CLEANED_FLAT_PATH,
    DATA_DICTIONARY_PATH,
    DATA_QUALITY_REPORT_PATH,
    DIM_CUSTOMER_PATH,
    DIM_DATE_PATH,
    DIM_GEOGRAPHY_PATH,
    DIM_PRODUCT_PATH,
    FACT_SALES_PATH,
    RAW_FILE_PATH,
    RECONCILIATION_JSON_PATH,
)


class TestETLPipeline(unittest.TestCase):
    """Verify raw immutability, cleaning logic, financial accuracy, and star schema."""

    def test_raw_file_unchanged_and_expected_shape(self) -> None:
        self.assertTrue(RAW_FILE_PATH.exists())
        raw_df = load_raw_data()
        self.assertEqual(raw_df.shape, (9994, 21))

    def test_cleaning_reconciliation_and_calculations(self) -> None:
        raw_df = load_raw_data()
        cleaned_df, audit = clean_superstore_data(raw_df)

        self.assertEqual(audit["raw_summary"]["row_count"], 9994)
        self.assertEqual(audit["removed_duplicates_summary"]["row_count"], 1)
        self.assertEqual(len(cleaned_df), 9993)

        expected_sales = round(
            audit["raw_summary"]["total_sales"] - audit["removed_duplicates_summary"]["total_sales"],
            4,
        )
        expected_profit = round(
            audit["raw_summary"]["total_profit"] - audit["removed_duplicates_summary"]["total_profit"],
            4,
        )
        self.assertAlmostEqual(float(cleaned_df["sales"].sum()), expected_sales, places=4)
        self.assertAlmostEqual(float(cleaned_df["profit"].sum()), expected_profit, places=4)

        # Verify derived calculations row-by-row
        cost_diff = (cleaned_df["sales"] - cleaned_df["profit"] - cleaned_df["cost_amount"]).abs().max()
        self.assertLess(cost_diff, 1e-3)
        gross_diff = (
            cleaned_df["gross_sales"] * (1.0 - cleaned_df["discount"]) - cleaned_df["sales"]
        ).abs().max()
        self.assertLess(gross_diff, 1e-3)

    def test_processed_artifacts_and_star_schema_integrity(self) -> None:
        for path in [
            CLEANED_FLAT_PATH,
            FACT_SALES_PATH,
            DIM_CUSTOMER_PATH,
            DIM_PRODUCT_PATH,
            DIM_GEOGRAPHY_PATH,
            DIM_DATE_PATH,
            RECONCILIATION_JSON_PATH,
            DATA_QUALITY_REPORT_PATH,
            DATA_DICTIONARY_PATH,
        ]:
            self.assertTrue(path.exists(), f"Missing artifact: {path}")

        fact = pd.read_csv(FACT_SALES_PATH)
        dim_cust = pd.read_csv(DIM_CUSTOMER_PATH)
        dim_prod = pd.read_csv(DIM_PRODUCT_PATH)
        dim_geo = pd.read_csv(DIM_GEOGRAPHY_PATH, dtype={"postal_code": str})
        dim_date = pd.read_csv(DIM_DATE_PATH)
        audit = json.loads(RECONCILIATION_JSON_PATH.read_text(encoding="utf-8"))

        self.assertEqual(len(fact), 9993)
        self.assertTrue(dim_cust["customer_key"].is_unique)
        self.assertTrue(dim_prod["product_key"].is_unique)
        self.assertTrue(dim_geo["geography_key"].is_unique)
        self.assertTrue(dim_date["date_key"].is_unique)
        self.assertTrue(dim_geo["postal_code"].str.fullmatch(r"\d{5}").all())

        # Referential integrity
        self.assertTrue(set(fact["customer_key"]).issubset(set(dim_cust["customer_key"])))
        self.assertTrue(set(fact["product_key"]).issubset(set(dim_prod["product_key"])))
        self.assertTrue(set(fact["geography_key"]).issubset(set(dim_geo["geography_key"])))
        self.assertTrue(set(fact["order_date_key"]).issubset(set(dim_date["date_key"])))
        self.assertTrue(set(fact["ship_date_key"]).issubset(set(dim_date["date_key"])))

        # Sales & Profit match reconciliation summary
        self.assertAlmostEqual(
            float(fact["sales"].sum()),
            audit["cleaned_summary"]["total_sales"],
            places=4,
        )
        self.assertAlmostEqual(
            float(fact["profit"].sum()),
            audit["cleaned_summary"]["total_profit"],
            places=4,
        )


if __name__ == "__main__":
    unittest.main()
