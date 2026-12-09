"""Shared paths and dataset configuration for the Sales Performance Dashboard."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DOCS_DIR = PROJECT_ROOT / "docs"

RAW_FILENAME = "Sample - Superstore.csv"
RAW_FILE_PATH = DATA_RAW_DIR / RAW_FILENAME
RAW_ENCODING = "cp1252"

CLEANED_FLAT_PATH = DATA_PROCESSED_DIR / "superstore_cleaned.csv"
FACT_SALES_PATH = DATA_PROCESSED_DIR / "fact_sales.csv"
DIM_CUSTOMER_PATH = DATA_PROCESSED_DIR / "dim_customer.csv"
DIM_PRODUCT_PATH = DATA_PROCESSED_DIR / "dim_product.csv"
DIM_GEOGRAPHY_PATH = DATA_PROCESSED_DIR / "dim_geography.csv"
DIM_DATE_PATH = DATA_PROCESSED_DIR / "dim_date.csv"
RECONCILIATION_JSON_PATH = DATA_PROCESSED_DIR / "reconciliation_summary.json"

DATA_QUALITY_REPORT_PATH = DOCS_DIR / "data_quality_report.md"
DATA_DICTIONARY_PATH = DOCS_DIR / "data_dictionary.md"

DATASET_SOURCES = [
    (
        "Hugging Face (s-a-n-08/superstoredataset1)",
        "https://huggingface.co/s-a-n-08/superstoredataset1/resolve/main/Sample%20-%20Superstore.csv",
    ),
    (
        "Hugging Face Raw (s-a-n-08/superstoredataset1)",
        "https://huggingface.co/s-a-n-08/superstoredataset1/raw/main/Sample%20-%20Superstore.csv",
    ),
]
