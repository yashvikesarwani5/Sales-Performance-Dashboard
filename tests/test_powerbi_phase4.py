"""Automated validation tests for Power BI Project (PBIP), TMDL, Theme, and DAX."""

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
            RPT_DIR / "definition" / "bookmarks" / "bookmarks.json",
            RPT_DIR / "definition" / "bookmarks" / "BookmarkResetFilters.bookmark.json",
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
        self.assertIn("fromColumn: FACT_SALES.delivery_date_key", rel_text)
        self.assertIn("isActive: false", rel_text)

        required_measures = [
            "Total Sales",
            "Total Profit",
            "Total Cost",
            "Total Orders",
            "Total Quantity",
            "Average Order Value",
            "Profit Margin %",
            "Total Customers",
            "Total Products",
            "Average Discount",
            "Average Customer Rating",
            "Avg Delivery Days",
            "Total Returns",
            "Return Rate %",
            "Previous Month Sales",
            "MoM Sales Growth %",
            "Previous Year Sales",
            "YoY Sales Growth %",
            "Running Total Sales",
            "Sales Contribution %",
            "Sales by Delivery Date",
            "Repeat Customers",
            "Repeat Customer Sales %",
            "Product Sales Rank",
            "Product Profit Rank",
            "Customer Sales Rank",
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
            for idx, line in enumerate(text.splitlines(), start=1):
                self.assertFalse(
                    line.startswith(" "),
                    f"Leading space indentation at {tmdl_path.name}:{idx}: {line!r}",
                )

        model_text = (SM_DIR / "definition" / "model.tmdl").read_text(encoding="utf-8")
        indented_refs = re.findall(r"^[ \t]+ref\s+\w+.*$", model_text, flags=re.MULTILINE)
        self.assertEqual(indented_refs, [])

        root_table_refs = re.findall(r"^ref table (\S+)$", model_text, flags=re.MULTILINE)
        self.assertEqual(
            set(root_table_refs),
            {"DIM_CUSTOMER", "DIM_PRODUCT", "DIM_GEOGRAPHY", "DIM_DATE", "FACT_SALES", "_Measures"},
        )

    def test_pbir_visual_bindings_and_no_overlaps(self) -> None:
        valid_columns: dict[str, set[str]] = {}
        for tname in ["FACT_SALES", "DIM_CUSTOMER", "DIM_PRODUCT", "DIM_GEOGRAPHY", "DIM_DATE"]:
            txt = (SM_DIR / "definition" / "tables" / f"{tname}.tmdl").read_text(encoding="utf-8")
            valid_columns[tname] = set(re.findall(r"^\s*sourceColumn:\s*(\S+)", txt, flags=re.MULTILINE))

        measures_txt = (SM_DIR / "definition" / "tables" / "_Measures.tmdl").read_text(encoding="utf-8")
        valid_measures = set(re.findall(r"^\tmeasure '([^']+)' =", measures_txt, flags=re.MULTILINE))

        def _extract_refs(node: object) -> list[tuple[str, str, str]]:
            refs: list[tuple[str, str, str]] = []
            if isinstance(node, dict):
                for kind in ("Column", "Measure"):
                    if kind in node and isinstance(node[kind], dict):
                        expr = node[kind].get("Expression", {}).get("SourceRef", {})
                        ent = expr.get("Entity")
                        prop = node[kind].get("Property")
                        if ent and prop:
                            refs.append((kind, ent, prop))
                for val in node.values():
                    refs.extend(_extract_refs(val))
            elif isinstance(node, list):
                for item in node:
                    refs.extend(_extract_refs(item))
            return refs

        pages_meta = json.loads((RPT_DIR / "definition" / "pages" / "pages.json").read_text(encoding="utf-8"))
        self.assertEqual(len(pages_meta["pageOrder"]), 5)

        total_visuals = 0
        for page_name in pages_meta["pageOrder"]:
            page_dir = RPT_DIR / "definition" / "pages" / page_name
            page_obj = json.loads((page_dir / "page.json").read_text(encoding="utf-8"))
            visual_files = sorted((page_dir / "visuals").glob("*/visual.json"))
            self.assertGreater(len(visual_files), 0)

            rects = []
            slicers_seen = set()
            for vf in visual_files:
                vis = json.loads(vf.read_text(encoding="utf-8"))
                total_visuals += 1
                rects.append((vf.parent.name, vis["position"]))
                for kind, ent, prop in _extract_refs(vis):
                    if kind == "Column":
                        self.assertIn(ent, valid_columns, f"Unknown entity {ent} in {vf}")
                        self.assertIn(prop, valid_columns[ent], f"Unknown column {ent}.{prop} in {vf}")
                    else:
                        self.assertEqual(ent, "_Measures", f"Measure {prop} must reference _Measures in {vf}")
                        self.assertIn(prop, valid_measures, f"Unknown measure {prop} in {vf}")
                if vis["visual"]["visualType"] == "slicer":
                    slicers_seen.add(vis["visual"]["syncGroup"]["groupName"])

            for i, (n1, r1) in enumerate(rects):
                for n2, r2 in rects[i + 1 :]:
                    ox = r1["x"] < r2["x"] + r2["width"] and r1["x"] + r1["width"] > r2["x"]
                    oy = r1["y"] < r2["y"] + r2["height"] and r1["y"] + r1["height"] > r2["y"]
                    self.assertFalse(ox and oy, f"Overlapping visuals on {page_name}: {n1} and {n2}")

            if page_name != "page05OrderTooltip":
                self.assertEqual(
                    slicers_seen,
                    {"OrderDateSync", "RegionSync", "CategorySync", "SegmentSync", "ShipModeSync"},
                )
            else:
                self.assertEqual(page_obj.get("type"), "Tooltip")
                self.assertEqual(page_obj.get("visibility"), "HiddenInViewMode")
                self.assertEqual(page_obj.get("pageBinding", {}).get("type"), "Tooltip")

        self.assertEqual(total_visuals, 61)

        page_prefixes = {
            "page01SalesOverview": "p1",
            "page02ProductAnalysis": "p2",
            "page03RegionalAnalysis": "p3",
            "page04CustomerAnalysis": "p4",
        }
        for page_name, prefix in page_prefixes.items():
            btn = json.loads(
                (RPT_DIR / "definition" / "pages" / page_name / "visuals" / f"{prefix}_reset_btn" / "visual.json").read_text(
                    encoding="utf-8"
                )
            )
            objs = btn["visual"]["objects"]
            text_selectors = [e for e in objs.get("text", []) if e.get("selector", {}).get("id") == "default"]
            icon_selectors = [e for e in objs.get("icon", []) if e.get("selector", {}).get("id") == "default"]
            self.assertEqual(text_selectors[0]["properties"]["text"]["expr"]["Literal"]["Value"], "'Reset Filters'")
            self.assertEqual(icon_selectors[0]["properties"]["shapeType"]["expr"]["Literal"]["Value"], "'reset'")


if __name__ == "__main__":
    unittest.main()
