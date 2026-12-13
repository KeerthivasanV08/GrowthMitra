"""Evaluation runner for Content Novelty & Deterministic Brand Claim Verification."""

from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from ml.common.paths import EVALUATION_REPORTS_DIR, PROCESSED_DOMAINS
from ml.common.utils import read_json, utc_now_iso, write_json
from ml.inference.brand_rag_verifier import BrandRAGVerifier


def run_evaluation() -> Dict[str, Any]:
    novelty_eval = read_json(EVALUATION_REPORTS_DIR / "novelty_evaluation.json", default={})
    products = pd.read_csv(PROCESSED_DOMAINS["content"] / "products_clean.csv")
    in_stock = products[products["available_stock"] > 0].iloc[0]

    verifier = BrandRAGVerifier()
    rag_ctx = verifier.retrieve_brand_context(str(in_stock["tenant_id"]), str(in_stock["product_name"]))
    valid_res = verifier.verify_draft_claims(
        tenant_id=str(in_stock["tenant_id"]),
        product_id=str(in_stock["product_id"]),
        draft_text=f"Check out {in_stock['product_name']} at Rs {in_stock['price']}!",
        offered_price=float(in_stock["price"]),
        offered_discount_pct=0.0,
    )
    bad_res = verifier.verify_draft_claims(
        tenant_id=str(in_stock["tenant_id"]),
        product_id=str(in_stock["product_id"]),
        draft_text=f"95% discount guaranteed! {in_stock['prohibited_claims']}",
        offered_discount_pct=95.0,
    )

    assert valid_res.passed, f"Valid claim check unexpectedly failed: {valid_res.violations}"
    assert not bad_res.passed, "Unauthorized 95% discount + prohibited claim should be flagged!"

    report = {
        "evaluated_at": utc_now_iso(),
        "novelty_metrics": novelty_eval,
        "rag_claim_verification_checks": {
            "rag_stories_retrieved": len(rag_ctx["retrieved_brand_stories"]),
            "valid_draft_passed": valid_res.passed,
            "prohibited_draft_flagged": not bad_res.passed,
            "flagged_violations_sample": bad_res.violations,
        },
    }
    write_json(EVALUATION_REPORTS_DIR / "content_rag_evaluation.json", report)
    return report


if __name__ == "__main__":
    run_evaluation()
