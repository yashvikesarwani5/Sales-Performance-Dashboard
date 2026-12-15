"""Shared paths and dataset configuration for the Sales Performance Dashboard."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DOCS_DIR = PROJECT_ROOT / "docs"
SUBMISSION_DIR = PROJECT_ROOT / "HCL_Career_Shaper_Final_Submission"

RAW_FILENAME = "retail_customer_sales_dataset.csv"
RAW_FILE_PATH = DATA_RAW_DIR / RAW_FILENAME
RAW_ENCODING = "utf-8"

CLEANED_FLAT_PATH = DATA_PROCESSED_DIR / "Cleaned_Retail_Customer_Sales_Dataset.csv"
SUBMISSION_CLEANED_PATH = SUBMISSION_DIR / "Cleaned_Retail_Customer_Sales_Dataset.csv"
FACT_SALES_PATH = DATA_PROCESSED_DIR / "fact_sales.csv"
DIM_CUSTOMER_PATH = DATA_PROCESSED_DIR / "dim_customer.csv"
DIM_PRODUCT_PATH = DATA_PROCESSED_DIR / "dim_product.csv"
DIM_GEOGRAPHY_PATH = DATA_PROCESSED_DIR / "dim_geography.csv"
DIM_DATE_PATH = DATA_PROCESSED_DIR / "dim_date.csv"
RECONCILIATION_JSON_PATH = DATA_PROCESSED_DIR / "reconciliation_summary.json"

DATA_QUALITY_REPORT_PATH = DOCS_DIR / "data_quality_report.md"
DATA_DICTIONARY_PATH = DOCS_DIR / "data_dictionary.md"
BUSINESS_INSIGHTS_PATH = DOCS_DIR / "business_insights.md"
KPI_DEFINITIONS_PATH = DOCS_DIR / "kpi_definitions.md"
