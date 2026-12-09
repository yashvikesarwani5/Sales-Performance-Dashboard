"""Static validation tests for Phase 3 Oracle SQL scripts and data loader."""

from __future__ import annotations

import importlib.util
import re
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_ROOT / "sql"


def _strip_sql_comments(sql_text: str) -> str:
    """Remove -- single-line and /* */ block comments for static syntax checks."""
    no_block = re.sub(r"/\*.*?\*/", " ", sql_text, flags=re.DOTALL)
    return re.sub(r"--[^\n]*", " ", no_block)


class TestOracleSQLPhase3(unittest.TestCase):
    """Verify Phase 3 SQL scripts, Oracle syntax compatibility, views, and loader."""

    def test_expected_files_exist(self) -> None:
        expected_paths = [
            SQL_DIR / "ddl" / "01_create_dimensions.sql",
            SQL_DIR / "ddl" / "02_create_fact_table.sql",
            SQL_DIR / "ddl" / "03_constraints_indexes.sql",
            SQL_DIR / "loading" / "01_sql_loader_controls" / "dim_customer.ctl",
            SQL_DIR / "loading" / "01_sql_loader_controls" / "dim_product.ctl",
            SQL_DIR / "loading" / "01_sql_loader_controls" / "dim_geography.ctl",
            SQL_DIR / "loading" / "01_sql_loader_controls" / "dim_date.ctl",
            SQL_DIR / "loading" / "01_sql_loader_controls" / "fact_sales.ctl",
            SQL_DIR / "loading" / "02_load_data.py",
            SQL_DIR / "loading" / "03_load_instructions.md",
            SQL_DIR / "queries" / "01_basic_kpis.sql",
            SQL_DIR / "queries" / "02_sales_trends.sql",
            SQL_DIR / "queries" / "03_product_analysis.sql",
            SQL_DIR / "queries" / "04_regional_analysis.sql",
            SQL_DIR / "queries" / "05_customer_analysis.sql",
            SQL_DIR / "queries" / "06_advanced_analytics.sql",
            SQL_DIR / "views" / "01_dashboard_views.sql",
            SQL_DIR / "validation" / "01_validate_database.sql",
            SQL_DIR / "documentation" / "oracle_setup_guide.md",
            SQL_DIR / "documentation" / "schema_documentation.md",
        ]
        for path in expected_paths:
            self.assertTrue(path.exists(), f"Missing Phase 3 file: {path}")

    def test_oracle_compatibility_no_forbidden_syntax(self) -> None:
        sql_files = sorted(SQL_DIR.rglob("*.sql"))
        self.assertGreaterEqual(len(sql_files), 11)

        forbidden_patterns = [
            (r"\bLIMIT\s+\d+", "MySQL/PostgreSQL LIMIT clause"),
            (r"\bIFNULL\s*\(", "MySQL IFNULL()"),
            (r"\bDATE_FORMAT\s*\(", "MySQL DATE_FORMAT()"),
            (r"\bAUTO_INCREMENT\b", "MySQL AUTO_INCREMENT"),
            (r"\bSERIAL\b", "PostgreSQL SERIAL"),
            (r"\b(?:FROM|JOIN)\s+[A-Za-z0-9_]+\s+AS\s+[A-Za-z0-9_]+", "Unsupported AS for table alias in Oracle"),
            (r"::", "PostgreSQL :: cast operator"),
        ]

        for sql_file in sql_files:
            cleaned = _strip_sql_comments(sql_file.read_text(encoding="utf-8"))
            for pattern, label in forbidden_patterns:
                match = re.search(pattern, cleaned, flags=re.IGNORECASE)
                self.assertIsNone(
                    match,
                    f"{label} found in {sql_file.name}: {match.group(0) if match else ''}",
                )

    def test_identifier_lengths_within_30_chars(self) -> None:
        ddl_and_views = [
            SQL_DIR / "ddl" / "01_create_dimensions.sql",
            SQL_DIR / "ddl" / "02_create_fact_table.sql",
            SQL_DIR / "ddl" / "03_constraints_indexes.sql",
            SQL_DIR / "views" / "01_dashboard_views.sql",
        ]
        obj_pattern = re.compile(
            r"\b(?:CREATE\s+(?:OR\s+REPLACE\s+)?(?:TABLE|VIEW|INDEX)|CONSTRAINT)\s+([A-Z0-9_]+)",
            flags=re.IGNORECASE,
        )
        for path in ddl_and_views:
            text = _strip_sql_comments(path.read_text(encoding="utf-8"))
            for match in obj_pattern.finditer(text):
                ident = match.group(1)
                self.assertLessEqual(
                    len(ident),
                    30,
                    f"Oracle identifier exceeds 30 chars in {path.name}: {ident} ({len(ident)})",
                )

    def test_required_views_and_query_count(self) -> None:
        views_sql = (SQL_DIR / "views" / "01_dashboard_views.sql").read_text(encoding="utf-8")
        expected_views = [
            "VW_SALES_KPI",
            "VW_MONTHLY_SALES",
            "VW_TOP_10_PRODUCTS",
            "VW_REGIONAL_SALES",
            "VW_CATEGORY_SALES",
            "VW_CUSTOMER_PERFORMANCE",
            "VW_SHIPPING_ANALYSIS",
        ]
        for view_name in expected_views:
            self.assertIn(f"CREATE OR REPLACE VIEW {view_name} AS", views_sql)

        query_files = sorted((SQL_DIR / "queries").glob("*.sql"))
        query_headers: list[str] = []
        for qf in query_files:
            query_headers.extend(
                re.findall(r"^--\s*Query\s+\d+:", qf.read_text(encoding="utf-8"), flags=re.MULTILINE)
            )
        self.assertGreaterEqual(len(query_headers), 22)

    def test_python_loader_payload_validation(self) -> None:
        loader_path = SQL_DIR / "loading" / "02_load_data.py"
        spec = importlib.util.spec_from_file_location("oracle_loader", loader_path)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        payloads = module.validate_payloads()
        self.assertEqual(len(payloads["DIM_CUSTOMER"]), 793)
        self.assertEqual(len(payloads["DIM_PRODUCT"]), 1894)
        self.assertEqual(len(payloads["DIM_GEOGRAPHY"]), 632)
        self.assertEqual(len(payloads["DIM_DATE"]), 1826)
        self.assertEqual(len(payloads["FACT_SALES"]), 9993)


    def test_ddl_tables_and_columns_match_views_and_queries(self) -> None:
        ddl_texts = [
            (SQL_DIR / "ddl" / "01_create_dimensions.sql").read_text(encoding="utf-8"),
            (SQL_DIR / "ddl" / "02_create_fact_table.sql").read_text(encoding="utf-8"),
        ]
        ddl_tables: dict[str, set[str]] = {}
        for txt in ddl_texts:
            for tbl, body in re.findall(r"CREATE TABLE\s+([A-Z0-9_]+)\s*\((.*?)\)\s*;", txt, flags=re.DOTALL):
                cols = {
                    line.strip().split()[0].upper()
                    for line in body.splitlines()
                    if line.strip() and not line.strip().upper().startswith("CONSTRAINT")
                }
                ddl_tables[tbl.upper()] = cols

        self.assertEqual(
            set(ddl_tables.keys()),
            {"DIM_CUSTOMER", "DIM_PRODUCT", "DIM_GEOGRAPHY", "DIM_DATE", "FACT_SALES"},
        )

        all_ddl_cols = set().union(*ddl_tables.values())
        views_sql = _strip_sql_comments((SQL_DIR / "views" / "01_dashboard_views.sql").read_text(encoding="utf-8"))
        # Verify every alias.COLUMN reference in views exists in DDL columns
        for col_ref in re.findall(r"\b[a-z]{1,3}\.([A-Z_][A-Z0-9_]*)\b", views_sql):
            self.assertIn(col_ref, all_ddl_cols, f"View references unknown column: {col_ref}")


if __name__ == "__main__":
    unittest.main()
