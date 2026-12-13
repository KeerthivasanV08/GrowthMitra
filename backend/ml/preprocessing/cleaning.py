"""Reusable data cleaning, missingness indicators, outlier checks, and text/language normalization."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd

from ml.common.utils import detect_script, normalize_unicode


def analyze_missingness(df: pd.DataFrame) -> Dict[str, Any]:
    total = max(len(df), 1)
    null_counts = {}
    for col in df.columns:
        s = df[col]
        cnt = int(s.isna().sum()) + int((s.astype(str).str.strip() == "").sum())
        if cnt > 0:
            null_counts[col] = {"count": cnt, "ratio": round(cnt / total, 6)}
    return {"total_rows": int(len(df)), "columns_with_missing": null_counts}


def add_missingness_indicators_and_impute(
    df: pd.DataFrame,
    numeric_cols: List[str],
    categorical_cols: List[str],
) -> pd.DataFrame:
    """Impute missing values without dropping rows; preserve missingness indicator flags."""
    out = df.copy()
    for col in numeric_cols:
        if col not in out.columns:
            continue
        series = pd.to_numeric(out[col], errors="coerce")
        miss_mask = series.isna()
        if miss_mask.any():
            out[f"{col}_is_missing"] = miss_mask.astype(int)
            med = float(series.median()) if not series.dropna().empty else 0.0
            out[col] = series.fillna(med)
        else:
            out[col] = series

    for col in categorical_cols:
        if col not in out.columns:
            continue
        s = out[col].astype(str).str.strip()
        miss_mask = out[col].isna() | (s == "") | (s.str.lower() == "nan")
        if miss_mask.any():
            out[f"{col}_is_missing"] = miss_mask.astype(int)
            out[col] = s.mask(miss_mask, "unknown")
        else:
            out[col] = s
    return out


def flag_numeric_outliers(df: pd.DataFrame, cols: List[str], z_thresh: float = 4.5) -> Dict[str, int]:
    """Detect extreme numeric outliers via robust MAD/IQR bounds without deleting legitimate high-value MSME orders."""
    outlier_counts: Dict[str, int] = {}
    for col in cols:
        if col not in df.columns:
            continue
        vals = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(vals) < 10:
            outlier_counts[col] = 0
            continue
        med = float(vals.median())
        mad = float(np.median(np.abs(vals - med)))
        if mad == 0:
            outlier_counts[col] = 0
            continue
        robust_z = 0.6745 * np.abs(vals - med) / mad
        outlier_counts[col] = int((robust_z > z_thresh).sum())
    return outlier_counts


def normalize_timestamps_utc(df: pd.DataFrame, ts_cols: List[str]) -> pd.DataFrame:
    out = df.copy()
    for col in ts_cols:
        if col in out.columns:
            out[col] = pd.to_datetime(out[col], errors="coerce", utc=True)
    return out


def normalize_text_and_detect_lang(text: str) -> Dict[str, str]:
    cleaned = normalize_unicode(text)
    script = detect_script(cleaned)
    low = cleaned.lower()
    if script == "Tamil":
        lang = "Tamil"
    elif script == "Devanagari":
        lang = "Hindi"
    elif script == "Mixed_Tamil_Latin":
        lang = "Tanglish"
    elif script == "Mixed_Devanagari_Latin":
        lang = "Hinglish"
    else:
        tanglish_markers = ("pannunga", "irukku", "evlo", "venum", "unga", "innaike", "romba", "aama", "sollunga")
        hinglish_markers = ("hai", "kya", "chahiye", "karo", "bhej", "hoon", "kitna", "bhai", "ji", "nahi")
        if any(f" {w} " in f" {low} " for w in tanglish_markers):
            lang = "Tanglish"
        elif any(f" {w} " in f" {low} " for w in hinglish_markers):
            lang = "Hinglish"
        else:
            lang = "English"
    return {"normalized_text": cleaned, "detected_script": script, "detected_language": lang}
