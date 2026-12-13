"""Official public dataset downloader and provenance recorder.

Downloads only from official/trustworthy URLs, preserves original row counts,
records licenses and transformations in dataset_manifest.json, and gracefully
documents any blocked/oversized/auth-gated sources without fabricating data.
"""

from __future__ import annotations

import io
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import requests

from ml.common.manifest import update_public_dataset_manifest
from ml.common.paths import PUBLIC_DATASETS_DIRS, ensure_directories
from ml.common.utils import get_logger, utc_now_iso

logger = get_logger(__name__)

# Cap automatic downloads at 150 MB to stay Render/local friendly
MAX_AUTO_DOWNLOAD_BYTES = 150 * 1024 * 1024
REQUEST_TIMEOUT = (10, 25)
HEADERS = {"User-Agent": "GrowthMitra-DataPipeline/1.0"}


@dataclass
class PublicSourceSpec:
    key: str
    name: str
    version: str
    url: str
    direct_download_url: Optional[str]
    licence: str
    attribution: str
    purpose: str
    manual_instructions: str


PUBLIC_SOURCES: List[PublicSourceSpec] = [
    PublicSourceSpec(
        key="bank_marketing",
        name="UCI Bank Marketing Dataset",
        version="2014 (UCI ID 222)",
        url="https://archive.ics.uci.edu/dataset/222/bank+marketing",
        direct_download_url="https://archive.ics.uci.edu/static/public/222/bank+marketing.zip",
        licence="CC BY 4.0",
        attribution="Moro, S., Rita, P., & Cortez, P. (2014). Bank Marketing [Dataset]. UCI Machine Learning Repository.",
        purpose="Campaign response prediction, customer contact history, classification baseline.",
        manual_instructions="Download bank+marketing.zip from https://archive.ics.uci.edu/dataset/222/bank+marketing and extract into data/raw/public/bank_marketing/.",
    ),
    PublicSourceSpec(
        key="online_retail",
        name="UCI Online Retail Dataset",
        version="2015 (UCI ID 352)",
        url="https://archive.ics.uci.edu/dataset/352/online+retail",
        direct_download_url="https://archive.ics.uci.edu/static/public/352/online+retail.zip",
        licence="CC BY 4.0",
        attribution="Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning Repository.",
        purpose="Transaction behaviour, RFM recency/frequency/monetary segmentation.",
        manual_instructions="Download online+retail.zip from https://archive.ics.uci.edu/dataset/352/online+retail and extract into data/raw/public/online_retail/.",
    ),
    PublicSourceSpec(
        key="dakshina",
        name="Google Dakshina Dataset",
        version="v1.0",
        url="https://github.com/google-research-datasets/dakshina",
        direct_download_url="https://storage.googleapis.com/gresearch/dakshina/dakshina_dataset_v1.0.tar",
        licence="CC BY-SA 4.0",
        attribution="Roark, B., et al. (2020). Processing South Asian Languages Written in the Latin Script: the Dakshina Dataset. LREC 2020.",
        purpose="Native-script and Latin-script transliteration, Romanized Indic text (Hindi/Tamil).",
        manual_instructions="Download dakshina_dataset_v1.0.tar (~1.5 GB) from https://github.com/google-research-datasets/dakshina and extract hi/ and ta/ lexicons to data/raw/public/dakshina/.",
    ),
    PublicSourceSpec(
        key="indiclid",
        name="AI4Bharat IndicLID",
        version="main",
        url="https://github.com/AI4Bharat/IndicLID",
        direct_download_url="https://raw.githubusercontent.com/AI4Bharat/IndicLID/main/README.md",
        licence="MIT License",
        attribution="Madhani, Y., et al. (2023). Bhasha-Abhijnaanam: Native-script and Romanized Language Identification for 22 Indic Languages. ACL 2023.",
        purpose="Indian language identification (native & Romanized scripts).",
        manual_instructions="Clone https://github.com/AI4Bharat/IndicLID or download Bhasha-Abhijnaanam benchmark via HuggingFace/AI4Bharat into data/raw/public/indiclid/.",
    ),
    PublicSourceSpec(
        key="sentimix",
        name="SemEval-2020 Task 9 SentiMix (Hinglish)",
        version="2020.semeval-1.100",
        url="https://aclanthology.org/2020.semeval-1.100/",
        direct_download_url="https://raw.githubusercontent.com/SentiMix/SentiMix/master/README.md",
        licence="Research / Competition Terms (SemEval-2020 Task 9)",
        attribution="Patwa, P., et al. (2020). SemEval-2020 Task 9: Overview of Sentiment Analysis of Code-Mixed Tweets.",
        purpose="Hinglish sentiment classification and code-mixed text processing.",
        manual_instructions="Obtain SemEval-2020 Task 9 Hinglish split from the official competition/LinCE portal (https://ritual.uh.edu/lince/) and place files in data/raw/public/sentimix/.",
    ),
    PublicSourceSpec(
        key="other_approved_sources",
        name="AI4Bharat IndicNLP / IndicTrans2 / BHASHINI References",
        version="reference",
        url="https://bhashini.gov.in/",
        direct_download_url=None,
        licence="IndicNLP/IndicTrans2: MIT; BHASHINI: Government of India API Terms (API Key Required)",
        attribution="AI4Bharat (IndicNLP, IndicTrans2) & Digital India BHASHINI Division.",
        purpose="Indic NLP normalization, translation (IndicTrans2), and Speech-to-Text/TTS (BHASHINI API).",
        manual_instructions="Configure BHASHINI_USER_ID and BHASHINI_API_KEY in .env for live ASR/TTS/translation; install ai4bharat packages offline if required.",
    ),
]


def _extract_zip_bytes(raw_bytes: bytes, dest_dir: Path) -> List[Path]:
    extracted: List[Path] = []
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
        zf.extractall(dest_dir)
        for member in zf.namelist():
            target = dest_dir / member
            if target.is_file():
                extracted.append(target)
                # Nested zip handling (UCI Bank Marketing contains bank.zip and bank-additional.zip)
                if target.suffix.lower() == ".zip":
                    nested_dir = target.parent / target.stem
                    nested_dir.mkdir(parents=True, exist_ok=True)
                    with zipfile.ZipFile(target) as nzf:
                        nzf.extractall(nested_dir)
                        for nm in nzf.namelist():
                            nt = nested_dir / nm
                            if nt.is_file():
                                extracted.append(nt)
    return extracted


def _inspect_downloaded_table(files: List[Path], key: str) -> Dict[str, Any]:
    """Inspect original row counts and columns without altering or duplicating rows."""
    if key == "bank_marketing":
        candidates = [f for f in files if f.name == "bank-full.csv"] or [f for f in files if f.suffix == ".csv"]
        if candidates:
            target = candidates[0]
            df = pd.read_csv(target, sep=";")
            return {
                "primary_file": str(target.name),
                "relative_path": str(target),
                "original_row_count": int(len(df)),
                "original_columns": list(df.columns),
            }
    if key == "online_retail":
        xlsx_files = [f for f in files if f.suffix.lower() in {".xlsx", ".xls"}]
        csv_files = [f for f in files if f.suffix.lower() == ".csv"]
        if csv_files:
            df = pd.read_csv(csv_files[0], encoding="latin1")
            return {
                "primary_file": csv_files[0].name,
                "relative_path": str(csv_files[0]),
                "original_row_count": int(len(df)),
                "original_columns": list(df.columns),
            }
        if xlsx_files:
            # Read xlsx safely even if openpyxl isn't installed via zipfile XML fallback or openpyxl
            try:
                df = pd.read_excel(xlsx_files[0])
                return {
                    "primary_file": xlsx_files[0].name,
                    "relative_path": str(xlsx_files[0]),
                    "original_row_count": int(len(df)),
                    "original_columns": list(df.columns),
                }
            except ImportError as exc:
                return {
                    "primary_file": xlsx_files[0].name,
                    "relative_path": str(xlsx_files[0]),
                    "original_row_count": None,
                    "original_columns": [],
                    "inspection_note": f"Downloaded .xlsx successfully; install openpyxl to parse Excel locally ({exc}).",
                }
    return {"primary_file": files[0].name if files else None, "original_row_count": None, "original_columns": []}


def ingest_public_source(spec: PublicSourceSpec) -> Dict[str, Any]:
    dest_dir = PUBLIC_DATASETS_DIRS[spec.key]
    dest_dir.mkdir(parents=True, exist_ok=True)
    record: Dict[str, Any] = {
        "dataset_name": spec.name,
        "key": spec.key,
        "version": spec.version,
        "original_url": spec.url,
        "direct_download_url": spec.direct_download_url,
        "licence": spec.licence,
        "attribution": spec.attribution,
        "purpose": spec.purpose,
        "download_date": utc_now_iso(),
        "status": "not_attempted",
        "original_row_count": None,
        "original_columns": [],
        "transformation_performed": "none (raw original preserved)",
        "manual_acquisition_instructions": spec.manual_instructions,
    }

    if not spec.direct_download_url:
        record["status"] = "manual_or_api_required"
        record["reason"] = "External API credentials or manual installation required (not auto-downloaded)."
        update_public_dataset_manifest(spec.key, record)
        return record

    # Check if already downloaded locally
    existing_files = [p for p in dest_dir.rglob("*") if p.is_file() and p.name != "README.txt"]
    if existing_files and spec.key in {"bank_marketing", "online_retail"}:
        csv_or_xlsx = [p for p in existing_files if p.suffix.lower() in {".csv", ".xlsx"}]
        if csv_or_xlsx:
            info = _inspect_downloaded_table(existing_files, spec.key)
            record.update(info)
            record["status"] = "downloaded"
            update_public_dataset_manifest(spec.key, record)
            logger.info("Using existing local public dataset '%s' (%s rows).", spec.key, info.get("original_row_count"))
            return record

    try:
        head_resp = requests.head(
            spec.direct_download_url, allow_redirects=True, timeout=REQUEST_TIMEOUT, headers=HEADERS
        )
        content_len = int(head_resp.headers.get("Content-Length", "0") or 0)
        if content_len > MAX_AUTO_DOWNLOAD_BYTES:
            mb = round(content_len / (1024 * 1024), 1)
            record["status"] = "skipped_oversized_for_repo"
            record["reason"] = f"Remote archive is {mb} MB (> 150 MB auto-download cap for Render/Git hygiene)."
            update_public_dataset_manifest(spec.key, record)
            logger.warning("Skipped oversized dataset '%s' (%s MB). Recorded manual instructions.", spec.key, mb)
            return record

        resp = requests.get(spec.direct_download_url, timeout=REQUEST_TIMEOUT, headers=HEADERS, stream=True)
        if resp.status_code != 200:
            record["status"] = "download_failed"
            record["reason"] = f"HTTP {resp.status_code} from {spec.direct_download_url}"
            update_public_dataset_manifest(spec.key, record)
            logger.warning("Failed downloading '%s': HTTP %s", spec.key, resp.status_code)
            return record

        chunks = []
        total_bytes = 0
        dl_start = time.monotonic()
        for chunk in resp.iter_content(chunk_size=1024 * 256):
            if not chunk:
                continue
            if time.monotonic() - dl_start > 25.0:
                record["status"] = "download_failed"
                record["reason"] = f"Download exceeded 25s wall-clock cap ({round(total_bytes / (1024 * 1024), 2)} MB received)."
                update_public_dataset_manifest(spec.key, record)
                logger.warning("Timed out downloading '%s' after 25s.", spec.key)
                return record
            total_bytes += len(chunk)
            if total_bytes > MAX_AUTO_DOWNLOAD_BYTES:
                record["status"] = "skipped_oversized_for_repo"
                record["reason"] = "Stream exceeded 150 MB auto-download cap."
                update_public_dataset_manifest(spec.key, record)
                return record
            chunks.append(chunk)
        content_bytes = b"".join(chunks)

        if spec.direct_download_url.endswith(".zip"):
            extracted = _extract_zip_bytes(content_bytes, dest_dir)
            info = _inspect_downloaded_table(extracted, spec.key)
            record.update(info)
            record["status"] = "downloaded"
            record["downloaded_files"] = [str(p.relative_to(dest_dir)) for p in extracted[:20]]
        else:
            fname = Path(spec.direct_download_url).name or "metadata.md"
            out_path = dest_dir / fname
            out_path.write_bytes(content_bytes)
            record["status"] = "metadata_only" if fname.lower().endswith(".md") else "downloaded"
            record["reason"] = (
                "Repository README fetched; full benchmark dataset requires manual download from official repo/LinCE portal."
                if fname.lower().endswith(".md")
                else "Downloaded reference file."
            )
            record["downloaded_files"] = [fname]

        update_public_dataset_manifest(spec.key, record)
        logger.info("Public source '%s' -> status=%s", spec.key, record["status"])
        return record
    except Exception as exc:
        record["status"] = "download_failed"
        record["reason"] = str(exc)
        update_public_dataset_manifest(spec.key, record)
        logger.warning("Could not download '%s': %s", spec.key, exc)
        return record


def run_public_ingestion() -> Dict[str, Any]:
    ensure_directories()
    results: Dict[str, Any] = {}
    for spec in PUBLIC_SOURCES:
        results[spec.key] = ingest_public_source(spec)
    return results


if __name__ == "__main__":
    summary = run_public_ingestion()
    for k, v in summary.items():
        print(f"{k}: status={v['status']} rows={v.get('original_row_count')} reason={v.get('reason', 'ok')}")
