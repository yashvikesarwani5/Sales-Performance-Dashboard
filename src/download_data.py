"""Download the Sample Superstore dataset into data/raw/ and record provenance."""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path

import requests

from src.config import DATA_RAW_DIR, DATASET_SOURCES, DOCS_DIR, RAW_FILE_PATH


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_dataset(force: bool = False) -> Path:
    """Download the raw Superstore CSV if absent (or when force=True)."""
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    if RAW_FILE_PATH.exists() and not force:
        print(f"Raw dataset already exists at: {RAW_FILE_PATH}")
        return RAW_FILE_PATH

    last_error: Exception | None = None
    for source_name, url in DATASET_SOURCES:
        try:
            print(f"Downloading from {source_name}: {url}")
            response = requests.get(url, timeout=60, allow_redirects=True)
            response.raise_for_status()
            if len(response.content) < 1000:
                raise ValueError(
                    f"Downloaded payload too small ({len(response.content)} bytes)"
                )

            RAW_FILE_PATH.write_bytes(response.content)
            file_hash = sha256_file(RAW_FILE_PATH)
            downloaded_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

            source_doc = DOCS_DIR / "data_source.md"
            source_doc.write_text(
                "\n".join(
                    [
                        "# Dataset Source & Provenance",
                        "",
                        "- **Dataset Name:** Sample Superstore Retail Sales Dataset",
                        f"- **Local Raw File:** `data/raw/{RAW_FILE_PATH.name}`",
                        f"- **Source Provider:** {source_name}",
                        f"- **Download URL:** {url}",
                        f"- **Downloaded At:** {downloaded_at}",
                        f"- **File Size (bytes):** {RAW_FILE_PATH.stat().st_size:,}",
                        f"- **SHA-256:** `{file_hash}`",
                        "- **Immutability Policy:** Raw file is kept strictly unmodified; all transformations run via Python scripts in `src/` and output to `data/processed/`.",
                        "",
                    ]
                ),
                encoding="utf-8",
            )
            print(
                f"Successfully downloaded {RAW_FILE_PATH.name} "
                f"({RAW_FILE_PATH.stat().st_size:,} bytes, SHA-256: {file_hash[:12]}...)"
            )
            return RAW_FILE_PATH
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            print(f"Failed from {source_name}: {exc}")

    raise RuntimeError(f"Unable to download Sample Superstore dataset: {last_error}")


if __name__ == "__main__":
    download_dataset()
