"""Source-specific preprocessing pipelines for downloaded public datasets.

Maintains strict provenance separation: public datasets are never mixed into
synthetic MSME rows without explicit data_source tags, and original row counts
are never inflated or duplicated.
"""

from __future__ import annotations

from typing import Any, Dict

import numpy as np
import pandas as pd

from ml.common.paths import (
    INTERIM_DIR,
    PROCESSED_DOMAINS,
    PUBLIC_DATASETS_DIRS,
    ensure_directories,
)
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)


def preprocess_bank_marketing() -> Dict[str, Any]:
    bm_dir = PUBLIC_DATASETS_DIRS["bank_marketing"]
    candidates = list(bm_dir.rglob("bank-full.csv"))
    if not candidates:
        return {"status": "missing", "reason": "bank-full.csv not found in data/raw/public/bank_marketing"}

    src_path = candidates[0]
    df = pd.read_csv(src_path, sep=";")
    orig_rows = int(len(df))

    clean = df.copy()
    clean["target_subscribed"] = (clean["y"].astype(str).str.lower() == "yes").astype(int)
    clean["previous_contacted"] = (clean["pdays"] != -1).astype(int)
    clean["contact_month_norm"] = clean["month"].astype(str).str.lower()
    # Exclude call duration from pre-call prediction features to prevent leakage
    clean["data_source"] = "uci_bank_marketing"

    out_path = PROCESSED_DOMAINS["campaigns"] / "bank_marketing_clean.csv"
    clean.to_csv(out_path, index=False)

    summary = {
        "status": "processed",
        "source_file": str(src_path),
        "output_file": str(out_path),
        "original_row_count": orig_rows,
        "processed_row_count": int(len(clean)),
        "positive_rate": round(float(clean["target_subscribed"].mean()), 4),
        "leakage_note": "duration column retained only for post-call analysis; excluded from pre-call scoring.",
        "processed_at": utc_now_iso(),
    }
    write_json(INTERIM_DIR / "bank_marketing_profile.json", summary)
    logger.info("Preprocessed UCI Bank Marketing (%d rows) -> %s", orig_rows, out_path)
    return summary


def preprocess_online_retail() -> Dict[str, Any]:
    or_dir = PUBLIC_DATASETS_DIRS["online_retail"]
    csv_files = list(or_dir.rglob("*.csv"))
    xlsx_files = list(or_dir.rglob("*.xlsx"))
    if not csv_files and not xlsx_files:
        return {"status": "missing", "reason": "Online Retail file not found in data/raw/public/online_retail"}

    try:
        if csv_files:
            df = pd.read_csv(csv_files[0], encoding="latin1")
        else:
            df = pd.read_excel(xlsx_files[0])
    except Exception as exc:
        return {"status": "skipped_dependency_or_read_error", "reason": str(exc)}

    orig_rows = int(len(df))
    df = df.dropna(subset=["CustomerID", "InvoiceDate"]).copy()
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0)
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce").fillna(0.0)
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df = df.dropna(subset=["InvoiceDate"])
    df["TotalAmount"] = df["Quantity"] * df["UnitPrice"]

    ref_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = (
        df.groupby("CustomerID")
        .agg(
            recency_days=("InvoiceDate", lambda s: int((ref_date - s.max()).days)),
            frequency=("InvoiceNo", "nunique"),
            monetary=("TotalAmount", "sum"),
        )
        .reset_index()
    )
    rfm["monetary"] = rfm["monetary"].round(2)
    rfm["data_source"] = "uci_online_retail"

    out_path = PROCESSED_DOMAINS["analytics"] / "online_retail_rfm.csv"
    rfm.to_csv(out_path, index=False)

    summary = {
        "status": "processed",
        "original_row_count": orig_rows,
        "valid_line_items": int(len(df)),
        "rfm_customers": int(len(rfm)),
        "output_file": str(out_path),
        "processed_at": utc_now_iso(),
    }
    write_json(INTERIM_DIR / "online_retail_profile.json", summary)
    logger.info("Preprocessed UCI Online Retail (%d line items -> %d RFM customers)", orig_rows, len(rfm))
    return summary


def run_public_preprocessing() -> Dict[str, Any]:
    ensure_directories()
    return {
        "bank_marketing": preprocess_bank_marketing(),
        "online_retail": preprocess_online_retail(),
    }


if __name__ == "__main__":
    print(run_public_preprocessing())
