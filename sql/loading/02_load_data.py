"""Load Phase 2 star-schema CSV files into Oracle Database using python-oracledb.

Required environment variables:
    ORACLE_USER      - Oracle database username
    ORACLE_PASSWORD  - Oracle database password
    ORACLE_DSN       - Oracle connection string (e.g. localhost:1521/FREEPDB1)

Optional environment variables (for Oracle Cloud Autonomous Database mTLS):
    ORACLE_WALLET_DIR       - Path to unzipped wallet directory
    ORACLE_WALLET_PASSWORD  - Wallet password

Usage:
    python sql/loading/02_load_data.py --dry-run   # Validate CSV mappings without DB
    python sql/loading/02_load_data.py             # Load all 5 star-schema tables
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any, Callable

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

try:
    from dotenv import load_dotenv

    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass


def _to_int(val: str) -> int:
    return int(val)


def _to_str(val: str) -> str:
    return val


def _to_dec(val: str) -> Decimal:
    return Decimal(val)


TABLE_SPECS: list[dict[str, Any]] = [
    {
        "table": "DIM_CUSTOMER",
        "csv_file": "dim_customer.csv",
        "columns": ["CUSTOMER_KEY", "CUSTOMER_ID", "CUSTOMER_NAME", "SEGMENT"],
        "csv_columns": ["customer_key", "customer_id", "customer_name", "segment"],
        "converters": [_to_int, _to_str, _to_str, _to_str],
        "insert_sql": (
            "INSERT INTO DIM_CUSTOMER (CUSTOMER_KEY, CUSTOMER_ID, CUSTOMER_NAME, SEGMENT) "
            "VALUES (:1, :2, :3, :4)"
        ),
    },
    {
        "table": "DIM_PRODUCT",
        "csv_file": "dim_product.csv",
        "columns": ["PRODUCT_KEY", "PRODUCT_ID", "CATEGORY", "SUB_CATEGORY", "PRODUCT_NAME"],
        "csv_columns": ["product_key", "product_id", "category", "sub_category", "product_name"],
        "converters": [_to_int, _to_str, _to_str, _to_str, _to_str],
        "insert_sql": (
            "INSERT INTO DIM_PRODUCT (PRODUCT_KEY, PRODUCT_ID, CATEGORY, SUB_CATEGORY, PRODUCT_NAME) "
            "VALUES (:1, :2, :3, :4, :5)"
        ),
    },
    {
        "table": "DIM_GEOGRAPHY",
        "csv_file": "dim_geography.csv",
        "columns": ["GEOGRAPHY_KEY", "COUNTRY", "REGION", "STATE", "CITY", "POSTAL_CODE"],
        "csv_columns": ["geography_key", "country", "region", "state", "city", "postal_code"],
        "converters": [_to_int, _to_str, _to_str, _to_str, _to_str, _to_str],
        "insert_sql": (
            "INSERT INTO DIM_GEOGRAPHY (GEOGRAPHY_KEY, COUNTRY, REGION, STATE, CITY, POSTAL_CODE) "
            "VALUES (:1, :2, :3, :4, :5, :6)"
        ),
    },
    {
        "table": "DIM_DATE",
        "csv_file": "dim_date.csv",
        "columns": [
            "DATE_KEY",
            "FULL_DATE",
            "YEAR",
            "QUARTER",
            "QUARTER_NAME",
            "MONTH_NUM",
            "MONTH_NAME",
            "MONTH_SHORT",
            "YEAR_MONTH",
            "DAY_OF_MONTH",
            "DAY_OF_WEEK",
            "DAY_NAME",
            "IS_WEEKEND",
        ],
        "csv_columns": [
            "date_key",
            "full_date",
            "year",
            "quarter",
            "quarter_name",
            "month_num",
            "month_name",
            "month_short",
            "year_month",
            "day_of_month",
            "day_of_week",
            "day_name",
            "is_weekend",
        ],
        "converters": [
            _to_int,
            _to_str,
            _to_int,
            _to_int,
            _to_str,
            _to_int,
            _to_str,
            _to_str,
            _to_str,
            _to_int,
            _to_int,
            _to_str,
            _to_int,
        ],
        "insert_sql": (
            "INSERT INTO DIM_DATE ("
            "DATE_KEY, FULL_DATE, YEAR, QUARTER, QUARTER_NAME, MONTH_NUM, "
            "MONTH_NAME, MONTH_SHORT, YEAR_MONTH, DAY_OF_MONTH, DAY_OF_WEEK, DAY_NAME, IS_WEEKEND"
            ") VALUES ("
            ":1, TO_DATE(:2, 'YYYY-MM-DD'), :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13"
            ")"
        ),
    },
    {
        "table": "FACT_SALES",
        "csv_file": "fact_sales.csv",
        "columns": [
            "SALES_LINE_KEY",
            "ROW_ID",
            "ORDER_ID",
            "ORDER_DATE_KEY",
            "SHIP_DATE_KEY",
            "SHIP_MODE",
            "CUSTOMER_KEY",
            "PRODUCT_KEY",
            "GEOGRAPHY_KEY",
            "SALES",
            "QUANTITY",
            "DISCOUNT",
            "PROFIT",
            "COST_AMOUNT",
            "GROSS_SALES",
            "DISCOUNT_AMOUNT",
            "PROFIT_MARGIN",
            "SHIPPING_DAYS",
        ],
        "csv_columns": [
            "sales_line_key",
            "row_id",
            "order_id",
            "order_date_key",
            "ship_date_key",
            "ship_mode",
            "customer_key",
            "product_key",
            "geography_key",
            "sales",
            "quantity",
            "discount",
            "profit",
            "cost_amount",
            "gross_sales",
            "discount_amount",
            "profit_margin",
            "shipping_days",
        ],
        "converters": [
            _to_int,
            _to_int,
            _to_str,
            _to_int,
            _to_int,
            _to_str,
            _to_int,
            _to_int,
            _to_int,
            _to_dec,
            _to_int,
            _to_dec,
            _to_dec,
            _to_dec,
            _to_dec,
            _to_dec,
            _to_dec,
            _to_int,
        ],
        "insert_sql": (
            "INSERT INTO FACT_SALES ("
            "SALES_LINE_KEY, ROW_ID, ORDER_ID, ORDER_DATE_KEY, SHIP_DATE_KEY, SHIP_MODE, "
            "CUSTOMER_KEY, PRODUCT_KEY, GEOGRAPHY_KEY, SALES, QUANTITY, DISCOUNT, PROFIT, "
            "COST_AMOUNT, GROSS_SALES, DISCOUNT_AMOUNT, PROFIT_MARGIN, SHIPPING_DAYS"
            ") VALUES ("
            ":1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13, :14, :15, :16, :17, :18"
            ")"
        ),
    },
]


def read_and_convert_csv(
    csv_path: Path,
    expected_headers: list[str],
    converters: list[Callable[[str], Any]],
) -> list[tuple[Any, ...]]:
    """Read a UTF-8 CSV file, verify header alignment, and convert bind values."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Processed CSV not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header != expected_headers:
            raise ValueError(
                f"Header mismatch in {csv_path.name}: got {header}, expected {expected_headers}"
            )
        rows: list[tuple[Any, ...]] = []
        for line_num, raw_row in enumerate(reader, start=2):
            if len(raw_row) != len(converters):
                raise ValueError(
                    f"Column count mismatch in {csv_path.name} line {line_num}"
                )
            rows.append(tuple(fn(val) for fn, val in zip(converters, raw_row)))
    return rows


def validate_payloads() -> dict[str, list[tuple[Any, ...]]]:
    """Load and validate all five star-schema CSV payloads in memory."""
    payloads: dict[str, list[tuple[Any, ...]]] = {}
    for spec in TABLE_SPECS:
        csv_path = DATA_PROCESSED_DIR / spec["csv_file"]
        rows = read_and_convert_csv(csv_path, spec["csv_columns"], spec["converters"])
        payloads[spec["table"]] = rows
        print(f"Verified {spec['csv_file']}: {len(rows):,} rows ready for {spec['table']}")
    return payloads


def load_into_oracle(batch_size: int = 1000) -> None:
    """Connect to Oracle via environment variables and load all star-schema tables."""
    user = os.getenv("ORACLE_USER")
    password = os.getenv("ORACLE_PASSWORD")
    dsn = os.getenv("ORACLE_DSN")
    if not user or not password or not dsn:
        raise EnvironmentError(
            "Missing required environment variables: ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN"
        )

    import oracledb  # Deferred import so --dry-run works even before installing oracledb

    payloads = validate_payloads()

    connect_kwargs: dict[str, Any] = {
        "user": user,
        "password": password,
        "dsn": dsn,
    }
    wallet_dir = os.getenv("ORACLE_WALLET_DIR")
    wallet_pw = os.getenv("ORACLE_WALLET_PASSWORD")
    if wallet_dir:
        connect_kwargs["config_dir"] = wallet_dir
        connect_kwargs["wallet_location"] = wallet_dir
        if wallet_pw:
            connect_kwargs["wallet_password"] = wallet_pw

    with oracledb.connect(**connect_kwargs) as conn:
        with conn.cursor() as cursor:
            # Clear tables in reverse FK dependency order for idempotent reloads
            for spec in reversed(TABLE_SPECS):
                cursor.execute(f"DELETE FROM {spec['table']}")
                print(f"Cleared existing rows from {spec['table']}")

            # Insert dimensions first, then FACT_SALES
            for spec in TABLE_SPECS:
                table = spec["table"]
                rows = payloads[table]
                for idx in range(0, len(rows), batch_size):
                    cursor.executemany(spec["insert_sql"], rows[idx : idx + batch_size])
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                loaded_count = cursor.fetchone()[0]
                if loaded_count != len(rows):
                    raise RuntimeError(
                        f"Row count mismatch on {table}: loaded {loaded_count}, expected {len(rows)}"
                    )
                print(f"Loaded {loaded_count:,} rows into {table}")

        conn.commit()
        print("All 5 star-schema tables loaded and committed successfully.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Load Superstore CSVs into Oracle Database.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate CSV headers, data types, and row counts without connecting to Oracle.",
    )
    parser.add_argument("--batch-size", type=int, default=1000, help="Batch size for executemany.")
    args = parser.parse_args()

    if args.dry_run:
        validate_payloads()
        print("Dry-run succeeded. Ready to load into Oracle once credentials are configured.")
        return 0

    load_into_oracle(batch_size=args.batch_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
