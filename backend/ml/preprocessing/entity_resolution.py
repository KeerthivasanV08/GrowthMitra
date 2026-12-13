"""Privacy-preserving entity resolution with Unicode/transliteration normalization and fuzzy matching.

Never merges two people solely on similar names or locality; requires protected
pseudonymous identity keys or high-confidence multi-signal evidence, routing
uncertain matches to manual review.
"""

from __future__ import annotations

import re
from difflib import SequenceMatcher
from typing import Dict, List

import pandas as pd

from ml.common.utils import normalize_unicode, stable_hash

# Common Tamil/Hindi Latin transliteration normalizations
TRANSLIT_MAP = [
    (r"ph", "f"),
    (r"bh", "b"),
    (r"dh", "d"),
    (r"th", "t"),
    (r"kh", "k"),
    (r"sh", "s"),
    (r"aa+", "a"),
    (r"ee+", "i"),
    (r"oo+", "u"),
    (r"zh", "l"),
]


def normalize_indic_transliteration(name: str) -> str:
    s = normalize_unicode(name).lower()
    s = re.sub(r"[^a-z0-9\u0900-\u097f\u0B80-\u0BFF\s]", "", s)
    for pattern, repl in TRANSLIT_MAP:
        s = re.sub(pattern, repl, s)
    return re.sub(r"\s+", " ", s).strip()


def fuzzy_name_similarity(a: str, b: str) -> float:
    na = normalize_indic_transliteration(a)
    nb = normalize_indic_transliteration(b)
    if not na or not nb:
        return 0.0
    return round(SequenceMatcher(None, na, nb).ratio(), 4)


def resolve_customer_entities(
    leads_df: pd.DataFrame,
    identity_df: pd.DataFrame,
    manual_review_threshold: float = 0.88,
) -> Dict[str, object]:
    """Verify exact/protected identity resolution and flag uncertain matches for human review."""
    merged = leads_df[["lead_id", "tenant_id", "customer_id", "locality"]].merge(
        identity_df[
            [
                "lead_id",
                "pseudonymous_identity_key",
                "identity_match_group",
                "identity_source",
                "match_confidence",
            ]
        ],
        on="lead_id",
        how="left",
    )

    merged["match_confidence"] = pd.to_numeric(merged["match_confidence"], errors="coerce").fillna(0.0)
    merged["needs_manual_review"] = merged["match_confidence"] < manual_review_threshold

    # Guarantee deterministic fallback key if missing
    missing_key = merged["pseudonymous_identity_key"].isna() | (merged["pseudonymous_identity_key"] == "")
    if missing_key.any():
        merged.loc[missing_key, "pseudonymous_identity_key"] = [
            stable_hash(f"fallback:{cid}") for cid in merged.loc[missing_key, "customer_id"]
        ]

    # Validate no two distinct pseudonymous keys are merged into the same match group
    group_key_counts = merged.groupby("identity_match_group")["pseudonymous_identity_key"].nunique()
    conflicting_groups = int((group_key_counts > 1).sum())

    summary = {
        "total_leads_resolved": int(len(merged)),
        "unique_customers": int(merged["customer_id"].nunique()),
        "unique_identity_groups": int(merged["identity_match_group"].nunique()),
        "manual_review_flagged": int(merged["needs_manual_review"].sum()),
        "conflicting_identity_groups": conflicting_groups,
        "resolution_policy": "protected_hash_or_exact_id_only_never_name_locality_only",
    }
    return {"resolved_df": merged, "summary": summary}
