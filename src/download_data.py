"""Verify the compulsory Retail Customer Sales dataset in data/raw/ and record provenance."""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path

from src.config import DATA_RAW_DIR, DOCS_DIR, RAW_FILE_PATH


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_raw_dataset() -> Path:
    """Verify the raw dataset exists in data/raw/ and write SHA-256 provenance."""
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    if not RAW_FILE_PATH.exists():
        raise FileNotFoundError(
            f"Compulsory raw dataset not found at {RAW_FILE_PATH}. "
            "Place retail_customer_sales_dataset.csv inside data/raw/."
        )

    file_hash = sha256_file(RAW_FILE_PATH)
    recorded_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    source_doc = DOCS_DIR / "data_source.md"
    source_doc.write_text(
        "\n".join(
            [
                "# Dataset Source & Provenance",
                "",
                "- **Dataset Name:** Retail Customer Sales Dataset (HCL Tech Career Shaper Compulsory Dataset)",
                f"- **Local Raw File:** `data/raw/{RAW_FILE_PATH.name}`",
                "- **Source Provider:** Course / Program Instructor Supplied Dataset (`retail_customer_sales_dataset.csv`)",
                f"- **Verified At:** {recorded_at}",
                f"- **File Size (bytes):** {RAW_FILE_PATH.stat().st_size:,}",
                f"- **SHA-256:** `{file_hash}`",
                "- **Immutability Policy:** Raw file is preserved strictly unmodified; all cleaning and star-schema modeling run via `src/` scripts outputting to `data/processed/`.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(
        f"Verified raw dataset {RAW_FILE_PATH.name} "
        f"({RAW_FILE_PATH.stat().st_size:,} bytes, SHA-256: {file_hash[:12]}...)"
    )
    return RAW_FILE_PATH


if __name__ == "__main__":
    verify_raw_dataset()
