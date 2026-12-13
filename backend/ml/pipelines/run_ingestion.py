"""Pipeline Stage 1: Public dataset ingestion & provenance recording."""

from __future__ import annotations

from ml.ingestion.ingest_public_datasets import run_public_ingestion


def main() -> None:
    summary = run_public_ingestion()
    for k, v in summary.items():
        print(f"{k}: status={v['status']} rows={v.get('original_row_count')}")


if __name__ == "__main__":
    main()
