"""Pipeline Stage 2: Raw validation & domain preprocessing."""

from __future__ import annotations

from ml.preprocessing.preprocess_domains import preprocess_all_domains
from ml.validation.validate_datasets import run_validation


def main() -> None:
    val = run_validation()
    if val["overall_status"] != "PASS":
        raise SystemExit(1)
    preprocess_all_domains()


if __name__ == "__main__":
    main()
