"""Model 11: Brand RAG Retrieval & Deterministic Catalogue Claim Verification (Challenge C4)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd

from ml.common.paths import ARTIFACT_DOMAINS, PROCESSED_DOMAINS
from ml.inference.content_novelty_engine import cosine_sim_matrix


@dataclass
class ClaimVerificationResult:
    claim_check_status: str
    passed: bool
    violations: List[str]
    verified_facts_used: List[str]


class BrandRAGVerifier:
    """Retrieves grounded tenant context and deterministically validates price, discount, stock, margin, and claims."""

    def __init__(self) -> None:
        self.products = pd.read_csv(PROCESSED_DOMAINS["content"] / "products_clean.csv")
        self.stories = pd.read_csv(PROCESSED_DOMAINS["content"] / "approved_brand_stories.csv")
        self.businesses = pd.read_csv(PROCESSED_DOMAINS["lead_scoring"] / "businesses_clean.csv")
        self.embedder = joblib.load(ARTIFACT_DOMAINS["content"] / "content_embedder.pkl")

    def retrieve_brand_context(self, tenant_id: str, query: str, top_k: int = 3) -> Dict[str, Any]:
        biz_rows = self.businesses[self.businesses["tenant_id"] == tenant_id]
        prod_rows = self.products[(self.products["tenant_id"] == tenant_id) & (self.products["active"] == True)]
        story_rows = self.stories[self.stories["tenant_id"] == tenant_id]

        top_stories: List[Dict[str, Any]] = []
        if len(story_rows) > 0:
            q_vec = self.embedder.transform([query])
            s_vecs = self.embedder.transform(story_rows["story_text"].astype(str).tolist())
            sims = cosine_sim_matrix(q_vec, s_vecs)[0]
            best_idx = np.argsort(-sims)[:top_k]
            for idx in best_idx:
                row = story_rows.iloc[idx]
                top_stories.append(
                    {
                        "story_id": row["story_id"],
                        "story_type": row["story_type"],
                        "story_text": row["story_text"],
                        "similarity": round(float(sims[idx]), 4),
                    }
                )

        return {
            "business_profile": biz_rows.head(1).to_dict(orient="records"),
            "products": prod_rows.head(5).to_dict(orient="records"),
            "retrieved_brand_stories": top_stories,
        }

    def verify_draft_claims(
        self,
        tenant_id: str,
        product_id: str,
        draft_text: str,
        offered_price: Optional[float] = None,
        offered_discount_pct: Optional[float] = None,
    ) -> ClaimVerificationResult:
        """Deterministic catalogue compliance checks (never bypassed by LLM confidence)."""
        prod_match = self.products[(self.products["tenant_id"] == tenant_id) & (self.products["product_id"] == product_id)]
        if prod_match.empty:
            return ClaimVerificationResult(
                claim_check_status="flagged_unverified",
                passed=False,
                violations=["PRODUCT_NOT_FOUND_IN_TENANT_CATALOGUE"],
                verified_facts_used=[],
            )

        prod = prod_match.iloc[0]
        violations: List[str] = []
        verified: List[str] = [f"product={prod['product_name']}", f"catalogue_price={prod['price']}"]

        # Stock check
        if int(prod["available_stock"]) <= 0:
            violations.append("OUT_OF_STOCK_PROMOTION_BLOCKED")

        # Discount & margin guard
        disc_allowed = bool(prod["discount_allowed"])
        max_disc = float(prod["maximum_discount_percentage"])
        min_margin = float(prod["minimum_margin"])
        cat_price = float(prod["price"])

        if offered_discount_pct is not None and offered_discount_pct > 0:
            if not disc_allowed:
                violations.append("DISCOUNT_NOT_ALLOWED_FOR_PRODUCT")
            elif offered_discount_pct > max_disc:
                violations.append(f"DISCOUNT_EXCEEDS_MAX_{max_disc}PCT")
            elif (100.0 - offered_discount_pct) < (100.0 - max_disc) or offered_discount_pct > (100.0 - min_margin):
                violations.append("DISCOUNT_VIOLATES_MINIMUM_MARGIN")
            else:
                verified.append(f"approved_discount={offered_discount_pct}%")

        if offered_price is not None and offered_price < cat_price * (1.0 - max_disc / 100.0):
            violations.append("OFFERED_PRICE_BELOW_AUTHORIZED_FLOOR")

        # Text-based discount percentage detection
        pct_matches = re.findall(r"(\d{1,3})\s*%\s*(?:off|discount|छूट|தள்ளுபடி)", draft_text.lower())
        for pct_str in pct_matches:
            pct_val = float(pct_str)
            if not disc_allowed or pct_val > max_disc:
                violations.append(f"DRAFT_CLAIMS_UNAUTHORIZED_DISCOUNT_{pct_val}PCT")

        # Prohibited claim detection
        prohibited = str(prod["prohibited_claims"]).lower()
        if prohibited and prohibited in draft_text.lower():
            violations.append("PROHIBITED_CLAIM_DETECTED")

        if any(w in draft_text.lower() for w in ["100% guaranteed cure", "fake review", "verified celebrity"]):
            violations.append("UNVERIFIABLE_OR_FABRICATED_TESTIMONIAL_CLAIM")

        status = "verified" if not violations else "flagged_unverified"
        return ClaimVerificationResult(
            claim_check_status=status,
            passed=len(violations) == 0,
            violations=violations,
            verified_facts_used=verified,
        )
