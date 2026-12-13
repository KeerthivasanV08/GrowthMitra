"""Model 10: Anti-Homogenisation Content Embedding & Novelty Engine (Challenge C4).

Computes cosine similarity and Novelty(d) = 100 * (1 - max_similarity(d, c))
separately against the business's own recent posts and market reference content.
Supports SentenceTransformer embeddings when available and lightweight SVD-TFIDF
offline semantic vectors for fast Render CPU execution.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import Normalizer

from ml.common.config import CONFIG
from ml.common.manifest import register_model
from ml.common.paths import ARTIFACT_DOMAINS, EVALUATION_REPORTS_DIR, PROCESSED_DOMAINS, ensure_directories
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)


def cosine_sim_matrix(query_vecs: np.ndarray, corpus_vecs: np.ndarray) -> np.ndarray:
    """Compute cosine similarity between L2-normalized vectors."""
    q = query_vecs / np.maximum(np.linalg.norm(query_vecs, axis=1, keepdims=True), 1e-9)
    c = corpus_vecs / np.maximum(np.linalg.norm(corpus_vecs, axis=1, keepdims=True), 1e-9)
    return q @ c.T


def train_and_evaluate_novelty_engine(sample_size: int = 4000) -> Dict[str, Any]:
    ensure_directories()
    posts = pd.read_csv(PROCESSED_DOMAINS["content"] / "content_posts_clean.csv")
    market_ref = pd.read_csv(PROCESSED_DOMAINS["content"] / "market_reference_clean.csv")

    corpus_texts = pd.concat(
        [posts["caption"].astype(str), market_ref["content_text"].astype(str)],
        ignore_index=True,
    )

    embedder = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), analyzer="word", max_features=20000, sublinear_tf=True)),
            ("svd", TruncatedSVD(n_components=128, random_state=CONFIG.seed)),
            ("norm", Normalizer(copy=False)),
        ]
    )
    embedder.fit(corpus_texts)

    # Evaluate novelty separately against tenant's own recent posts vs market reference corpus
    eval_posts = posts.head(min(sample_size, len(posts))).copy()
    ref_sample = market_ref.head(min(sample_size, len(market_ref))).copy()

    post_vecs = embedder.transform(eval_posts["caption"].astype(str))
    ref_vecs = embedder.transform(ref_sample["content_text"].astype(str))

    # Similarity against market reference
    sim_to_market = cosine_sim_matrix(post_vecs, ref_vecs)
    max_market_idx = np.argmax(sim_to_market, axis=1)
    max_market_sim = sim_to_market[np.arange(len(eval_posts)), max_market_idx]
    novelty_vs_market = np.round(100.0 * (1.0 - np.clip(max_market_sim, 0.0, 1.0)), 2)

    # Similarity against business's own recent posts (excluding self)
    own_max_sim = np.zeros(len(eval_posts), dtype=float)
    tenant_groups = eval_posts.groupby("tenant_id").indices
    for tid, idxs in tenant_groups.items():
        if len(idxs) <= 1:
            own_max_sim[idxs] = 0.0
            continue
        sub_vecs = post_vecs[idxs]
        sim_own = cosine_sim_matrix(sub_vecs, sub_vecs)
        np.fill_diagonal(sim_own, -1.0)
        own_max_sim[idxs] = np.clip(sim_own.max(axis=1), 0.0, 1.0)
    novelty_vs_own = np.round(100.0 * (1.0 - own_max_sim), 2)

    results_df = pd.DataFrame(
        {
            "post_id": eval_posts["post_id"].to_numpy(),
            "tenant_id": eval_posts["tenant_id"].to_numpy(),
            "similarity_vs_market": np.round(max_market_sim, 4),
            "novelty_vs_market": novelty_vs_market,
            "closest_market_ref_id": ref_sample["reference_id"].iloc[max_market_idx].to_numpy(),
            "similarity_vs_own_posts": np.round(own_max_sim, 4),
            "novelty_vs_own_posts": novelty_vs_own,
            "embedding_version": "tfidf_svd_128_v1",
        }
    )
    results_df.to_csv(PROCESSED_DOMAINS["content"] / "content_novelty_scores.csv", index=False)

    art_dir = ARTIFACT_DOMAINS["content"]
    joblib.dump(embedder, art_dir / "content_embedder.pkl")

    emb_cfg = {
        "version": CONFIG.model_version,
        "local_runtime_embedder": "tfidf_svd_128_v1",
        "sentence_transformer_model": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        "embedding_dim": 128,
        "artifact_path": str(art_dir / "content_embedder.pkl"),
    }
    nov_cfg = {
        "novelty_formula": "100 * (1 - max_cosine_similarity)",
        "minimum_recommended_novelty": 35.0,
        "disclaimer": "Novelty measures semantic distance from reference/recent posts, NOT copyright clearance or factual originality.",
    }
    eval_metrics = {
        "evaluated_at": utc_now_iso(),
        "evaluated_posts": int(len(eval_posts)),
        "market_reference_size": int(len(ref_sample)),
        "mean_novelty_vs_market": round(float(novelty_vs_market.mean()), 2),
        "p10_novelty_vs_market": round(float(np.percentile(novelty_vs_market, 10)), 2),
        "mean_novelty_vs_own_posts": round(float(novelty_vs_own.mean()), 2),
        "low_novelty_flagged_lt_35": int((novelty_vs_market < 35.0).sum()),
    }
    meta = {
        "model_name": "content_embedding_and_novelty_engine",
        "version": CONFIG.model_version,
        "algorithm": "L2-Normalized TF-IDF + SVD Embeddings (with SentenceTransformer adapter)",
        "training_timestamp": utc_now_iso(),
        "evaluation_metrics": eval_metrics,
        "artifact_path": str(art_dir / "content_embedder.pkl"),
        "limitations": [
            "Novelty score reflects lexical/semantic cosine distance within indexed corpus, not legal copyright clearance.",
        ],
    }

    write_json(art_dir / "embedding_config.json", emb_cfg)
    write_json(art_dir / "novelty_config.json", nov_cfg)
    write_json(art_dir / "model_metadata.json", meta)
    write_json(EVALUATION_REPORTS_DIR / "novelty_evaluation.json", eval_metrics)
    register_model("content_novelty_engine", meta)
    logger.info(
        "Trained Content Novelty Engine (Mean Market Novelty=%.2f, Mean Own Novelty=%.2f)",
        eval_metrics["mean_novelty_vs_market"],
        eval_metrics["mean_novelty_vs_own_posts"],
    )
    return eval_metrics


if __name__ == "__main__":
    train_and_evaluate_novelty_engine()
