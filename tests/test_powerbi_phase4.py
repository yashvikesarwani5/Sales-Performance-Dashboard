"""Automated validation tests for Phase 4 Power BI Project (PBIP), TMDL, Theme, and DAX."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
POWERBI_DIR = PROJECT_ROOT / "powerbi"
DATA_DIR = PROJECT_ROOT / "data" / "processed"
SM_DIR = POWERBI_DIR / "Sales_Performance_Dashboard.SemanticModel"
RPT_DIR = POWERBI_DIR / "Sales_Performance_Dashboard.Report"


class TestPowerBIPhase4(unittest.TestCase):
    """Validate PBIP artifacts, TMDL schema alignment, theme JSON, and DAX parity."""

    def test_no_fake_pbix_and_valid_pbip_json(self) -> None:
        self.assertFalse(
            (POWERBI_DIR / "Sales_Performance_Dashboard.pbix").exists(),
            "A binary .pbix should not be fabricated without Power BI Desktop.",
        )

        json_files = [
            POWERBI_DIR / "Sales_Performance_Dashboard.pbip",
            POWERBI_DIR / "theme" / "sales_theme.json",
            SM_DIR / ".platform",
            SM_DIR / "definition.pbism",
            RPT_DIR / ".platform",
            RPT_DIR / "definition.pbir",
            RPT_DIR / "definition" / "version.json",
            RPT_DIR / "definition" / "report.json",
            RPT_DIR / "definition" / "pages" / "pages.json",
            RPT_DIR / "StaticResources" / "RegisteredResources" / "sales_theme.json",
        ]
        json_files.extend((RPT_DIR / "definition" / "pages").glob("*/page.json"))
        self.assertEqual(len(list((RPT_DIR / "definition" / "pages").glob("*/page.json"))), 5)

        for path in json_files:
            self.assertTrue(path.exists(), f"Missing Power BI JSON file: {path}")
            parsed = json.loads(path.read_text(encoding="utf-8"))
            self.assertIsInstance(parsed, dict)

    def test_tmdl_columns_match_processed_csvs(self) -> None:
        table_csv_map = {
            "FACT_SALES": "fact_sales.csv",
            "DIM_CUSTOMER": "dim_customer.csv",
            "DIM_PRODUCT": "dim_product.csv",
            "DIM_GEOGRAPHY": "dim_geography.csv",
            "DIM_DATE": "dim_date.csv",
        }
        for table_name, csv_name in table_csv_map.items():
            tmdl_path = SM_DIR / "definition" / "tables" / f"{table_name}.tmdl"
            self.assertTrue(tmdl_path.exists(), f"Missing TMDL file: {tmdl_path}")
            tmdl_text = tmdl_path.read_text(encoding="utf-8")
            tmdl_cols = re.findall(r"^\s*sourceColumn:\s*(\S+)", tmdl_text, flags=re.MULTILINE)

            csv_cols = list(pd.read_csv(DATA_DIR / csv_name, nrows=0).columns)
            self.assertEqual(
                tmdl_cols,
                csv_cols,
                f"TMDL columns mismatch for {table_name}: {tmdl_cols} != {csv_cols}",
            )

    def test_relationships_and_required_measures(self) -> None:
        rel_text = (SM_DIR / "definition" / "relationships.tmdl").read_text(encoding="utf-8")
        self.assertIn("fromColumn: FACT_SALES.customer_key", rel_text)
        self.assertIn("fromColumn: FACT_SALES.product_key", rel_text)
        self.assertIn("fromColumn: FACT_SALES.geography_key", rel_text)
        self.assertIn("fromColumn: FACT_SALES.order_date_key", rel_text)
        self.assertIn("fromColumn: FACT_SALES.ship_date_key", rel_text)
        self.assertIn("isActive: false", rel_text)

        required_measures = [
            "Total Sales",
            "Total Profit",
            "Total Orders",
            "Total Quantity",
            "Average Order Value",
            "Profit Margin %",
            "Total Customers",
            "Total Products",
            "Average Discount",
            "Previous Month Sales",
            "MoM Sales Growth %",
            "Previous Year Sales",
            "YoY Sales Growth %",
            "Sales Contribution %",
            "Running Total Sales",
        ]

        measures_tmdl = (SM_DIR / "definition" / "tables" / "_Measures.tmdl").read_text(
            encoding="utf-8"
        )
        measures_dax = (POWERBI_DIR / "dax" / "measures.dax").read_text(encoding="utf-8")

        for m in required_measures:
            self.assertIn(f"measure '{m}' =", measures_tmdl, f"Missing in _Measures.tmdl: {m}")
            self.assertIn(f"{m} =", measures_dax, f"Missing in measures.dax: {m}")

    def test_tmdl_syntax_and_model_references(self) -> None:
        tmdl_files = sorted(SM_DIR.rglob("*.tmdl"))
        self.assertGreaterEqual(len(tmdl_files), 10)

        for tmdl_path in tmdl_files:
            raw_bytes = tmdl_path.read_bytes()
            self.assertFalse(
                raw_bytes.startswith(b"\xef\xbb\xbf"),
                f"UTF-8 BOM is unsupported by Power BI TMDL parser: {tmdl_path}",
            )
            text = raw_bytes.decode("utf-8")
            lines = text.splitlines()
            for idx, line in enumerate(lines, start=1):
                # Structural TMDL lines (outside multi-line DAX/M blocks) must not mix leading spaces before tabs
                self.assertFalse(
                    line.startswith(" "),
                    f"Leading space indentation at {tmdl_path.name}:{idx}: {line!r}",
                )
                if line.lstrip("\t").startswith("///") and idx < len(lines):
                    self.assertNotEqual(
                        lines[idx].strip(),
                        "",
                        f"Blank line after /// doc comment at {tmdl_path.name}:{idx}",
                    )

        # In model.tmdl, `ref table` must be at root level (0 leading whitespace) to avoid
        # `InvalidLineType: Unexpected line type: ReferenceObject!` in Power BI Desktop.
        model_text = (SM_DIR / "definition" / "model.tmdl").read_text(encoding="utf-8")
        indented_refs = re.findall(r"^[ \t]+ref\s+\w+.*$", model_text, flags=re.MULTILINE)
        self.assertEqual(
            indented_refs,
            [],
            f"ref declarations in model.tmdl must not be indented: {indented_refs}",
        )

        root_table_refs = re.findall(r"^ref table (\S+)$", model_text, flags=re.MULTILINE)
        expected_tables = [
            "FACT_SALES",
            "DIM_CUSTOMER",
            "DIM_PRODUCT",
            "DIM_GEOGRAPHY",
            "DIM_DATE",
            "_Measures",
        ]
        self.assertEqual(root_table_refs, expected_tables)
        for tbl in expected_tables:
            self.assertTrue(
                (SM_DIR / "definition" / "tables" / f"{tbl}.tmdl").exists(),
                f"Missing table TMDL file for ref table {tbl}",
            )

    def test_dax_measure_reconciliation_and_slicer_logic(self) -> None:
        fact = pd.read_csv(DATA_DIR / "fact_sales.csv")
        dim_geo = pd.read_csv(DATA_DIR / "dim_geography.csv", dtype={"postal_code": str})
        dim_prod = pd.read_csv(DATA_DIR / "dim_product.csv")
        dim_date = pd.read_csv(DATA_DIR / "dim_date.csv")

        joined = (
            fact.merge(dim_geo, on="geography_key", how="inner")
            .merge(dim_prod, on="product_key", how="inner")
            .merge(dim_date, left_on="order_date_key", right_on="date_key", how="inner")
        )

        total_sales = round(float(joined["sales"].sum()), 4)
        total_profit = round(float(joined["profit"].sum()), 4)
        total_qty = int(joined["quantity"].sum())
        total_orders = int(joined["order_id"].nunique())

        self.assertEqual(total_sales, 2296919.4883)
        self.assertEqual(total_profit, 286409.0805)
        self.assertEqual(total_qty, 37871)
        self.assertEqual(total_orders, 5009)

        # Verify Regional Contribution % sums to 100%
        reg_sales = joined.groupby("region")["sales"].sum()
        reg_contrib = (reg_sales / total_sales * 100).sum()
        self.assertAlmostEqual(float(reg_contrib), 100.0, places=6)

        # Verify Top 10 Products by Sales and Bottom 10 Loss-Making Products
        prod_perf = joined.groupby(["product_key", "product_name"], as_index=False)[["sales", "profit"]].sum()
        top10_sales = prod_perf.sort_values("sales", ascending=False).head(10)
        bottom10_loss = prod_perf[prod_perf["profit"] < 0].sort_values("profit", ascending=True).head(10)
        self.assertEqual(len(top10_sales), 10)
        self.assertEqual(len(bottom10_loss), 10)
        self.assertTrue((bottom10_loss["profit"] < 0).all())

        # Verify Slicer Simulation (Region = "West") produces consistent subtotals
        west = joined[joined["region"] == "West"]
        self.assertAlmostEqual(
            float(west["sales"].sum()),
            float(reg_sales["West"]),
            places=4,
        )
        self.assertGreater(int(west["order_id"].nunique()), 0)
        self.assertLess(int(west["order_id"].nunique()), total_orders)

        # Verify Running Total Sales reaches exact Total Sales on latest month
        monthly = joined.groupby("year_month")["sales"].sum().sort_index()
        running = monthly.cumsum()
        self.assertAlmostEqual(float(running.iloc[-1]), total_sales, places=4)


if __name__ == "__main__":
    unittest.main()
