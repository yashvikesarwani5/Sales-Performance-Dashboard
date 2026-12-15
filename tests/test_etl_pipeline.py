"""Automated unit and integration tests for the Sales Performance ETL pipeline."""

from __future__ import annotations

import json
import unittest

import pandas as pd

from src.clean_data import clean_retail_data, load_raw_data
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
    SUBMISSION_CLEANED_PATH,
)


class TestETLPipeline(unittest.TestCase):
    """Verify raw dataset, cleaning logic, financial reconciliation, and star schema."""

    def test_raw_file_unchanged_and_expected_shape(self) -> None:
        self.assertTrue(RAW_FILE_PATH.exists())
        raw_df = load_raw_data()
        self.assertEqual(raw_df.shape, (7084, 24))

    def test_cleaning_reconciliation_and_calculations(self) -> None:
        raw_df = load_raw_data()
        cleaned_df, audit = clean_retail_data(raw_df)

        self.assertEqual(audit["raw_summary"]["row_count"], 7084)
        self.assertEqual(audit["removed_duplicates_summary"]["row_count"], 84)
        self.assertEqual(len(cleaned_df), 7000)

        expected_sales = round(
            audit["raw_summary"]["total_sales"] - audit["removed_duplicates_summary"]["total_sales"],
            2,
        )
        expected_profit = round(
            audit["raw_summary"]["total_profit"] - audit["removed_duplicates_summary"]["total_profit"],
            2,
        )
        self.assertAlmostEqual(float(cleaned_df["sales"].sum()), expected_sales, places=2)
        self.assertAlmostEqual(float(cleaned_df["profit"].sum()), expected_profit, places=2)

        # Verify zero nulls and algebraic accuracy
        self.assertEqual(int(cleaned_df.isna().sum().sum()), 0)
        profit_diff = (cleaned_df["sales"] - cleaned_df["cost"] - cleaned_df["profit"]).abs().max()
        self.assertLessEqual(profit_diff, 0.01)
        sales_diff = (
            (cleaned_df["quantity"] * cleaned_df["unit_price"] * (1.0 - cleaned_df["discount"])).round(2)
            - cleaned_df["sales"]
        ).abs().max()
        self.assertLessEqual(sales_diff, 0.01)

    def test_processed_artifacts_and_star_schema_integrity(self) -> None:
        for path in [
            CLEANED_FLAT_PATH,
            SUBMISSION_CLEANED_PATH,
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
        dim_geo = pd.read_csv(DIM_GEOGRAPHY_PATH)
        dim_date = pd.read_csv(DIM_DATE_PATH)
        audit = json.loads(RECONCILIATION_JSON_PATH.read_text(encoding="utf-8"))

        self.assertEqual(len(fact), 7000)
        self.assertEqual(len(dim_cust), 1576)
        self.assertEqual(len(dim_prod), 25)
        self.assertEqual(len(dim_geo), 48)
        self.assertEqual(len(dim_date), 1096)

        self.assertTrue(dim_cust["customer_key"].is_unique)
        self.assertTrue(dim_prod["product_key"].is_unique)
        self.assertTrue(dim_geo["geography_key"].is_unique)
        self.assertTrue(dim_date["date_key"].is_unique)
        self.assertTrue(fact["transaction_id"].is_unique)

        # Referential integrity
        self.assertTrue(set(fact["customer_key"]).issubset(set(dim_cust["customer_key"])))
        self.assertTrue(set(fact["product_key"]).issubset(set(dim_prod["product_key"])))
        self.assertTrue(set(fact["geography_key"]).issubset(set(dim_geo["geography_key"])))
        self.assertTrue(set(fact["order_date_key"]).issubset(set(dim_date["date_key"])))
        self.assertTrue(set(fact["delivery_date_key"]).issubset(set(dim_date["date_key"])))

        # Sales & Profit match reconciliation summary
        self.assertAlmostEqual(
            float(fact["sales"].sum()),
            audit["cleaned_summary"]["total_sales"],
            places=2,
        )
        self.assertAlmostEqual(
            float(fact["profit"].sum()),
            audit["cleaned_summary"]["total_profit"],
            places=2,
        )


if __name__ == "__main__":
    unittest.main()
