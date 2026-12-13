"""Model 4: Neo4j Account-Graph Intent Engine with consented relationship aggregation & temporal decay (Challenge C2)."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import networkx as nx
import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import ARTIFACT_DOMAINS, PROCESSED_DOMAINS, RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)

# Cypher templates for Neo4j import and explainable graph intent retrieval
CYPHER_IMPORT_STATEMENTS = [
    "CREATE CONSTRAINT lead_id_unique IF NOT EXISTS FOR (p:Person) REQUIRE p.lead_id IS UNIQUE",
    "CREATE CONSTRAINT tenant_id_unique IF NOT EXISTS FOR (b:Business) REQUIRE b.tenant_id IS UNIQUE",
    """
    UNWIND $rows AS row
    MERGE (src:Person {lead_id: row.source_entity_id})
    ON CREATE SET src.tenant_id = row.tenant_id, src.customer_id = row.source_customer_id
    MERGE (tgt:Person {lead_id: row.target_entity_id})
    ON CREATE SET tgt.tenant_id = row.tenant_id, tgt.customer_id = row.target_customer_id
    MERGE (src)-[r:ACCOUNT_LINK {relationship_id: row.relationship_id}]->(tgt)
    SET r.relationship_type = row.relationship_type,
        r.confidence = toFloat(row.confidence),
        r.evidence_source = row.evidence_source,
        r.evidence_timestamp = datetime(row.evidence_timestamp)
    """,
]

CYPHER_INTENT_QUERY = """
MATCH (target:Person {lead_id: $lead_id})-[r]-(neighbor:Person)
WHERE r.confidence >= $min_confidence
RETURN neighbor.lead_id AS neighbor_id,
       r.relationship_type AS relationship_type,
       r.confidence AS weight,
       neighbor.intent_signal AS neighbor_intent,
       duration.inDays(r.evidence_timestamp, datetime()).days AS age_days
"""


def compute_graph_intent_scores(
    decay_lambda: float = 0.03,
    min_confidence: float = 0.65,
) -> Dict[str, Any]:
    """Compute explainable, deduplicated, temporally decayed graph-intent scores G_i = sum(w_ij * I_j(0) * exp(-lambda*t))."""
    ensure_directories()
    rel_df = pd.read_csv(PROCESSED_DOMAINS["account_graph"] / "relationships_clean.csv")
    leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")
    events_df = pd.read_csv(RAW_SYNTHETIC_DIR / "lead_events.csv")

    # Enforce consented first-party relationship filter
    eligible = rel_df[(rel_df["eligible_for_graph"] == True) & (rel_df["confidence"] >= min_confidence)].copy()

    # Base neighbor intent signal I_j(0) from pre-conversion high-intent events (capped in [0, 1])
    high_intent_events = events_df[events_df["event_type"].isin(["quotation_request", "price_request", "callback_request", "referral"])]
    intent_counts = high_intent_events.groupby("lead_id")["event_id"].count().to_dict()
    base_intent = {lid: min(1.0, 0.25 * cnt) for lid, cnt in intent_counts.items()}

    # Reference date for temporal decay
    ev_ts = pd.to_datetime(eligible["evidence_timestamp"], utc=True, errors="coerce")
    ref_ts = ev_ts.max() if not ev_ts.dropna().empty else pd.Timestamp.utcnow()
    eligible["age_days"] = np.maximum(0.0, (ref_ts - ev_ts).dt.total_seconds() / 86400.0).fillna(0.0)

    # Deduplicate same (source, target) pairs keeping highest confidence to avoid double-counting correlated edges
    eligible = eligible.sort_values("confidence", ascending=False).drop_duplicates(
        subset=["source_entity_id", "target_entity_id"]
    )

    G = nx.Graph()
    for _, row in eligible.iterrows():
        src = str(row["source_entity_id"])
        tgt = str(row["target_entity_id"])
        w = float(row["confidence"])
        age = float(row["age_days"])
        G.add_edge(src, tgt, weight=w, age_days=age, rel_type=str(row["relationship_type"]))

    records = []
    for lid in leads_df["lead_id"].astype(str):
        if lid not in G:
            records.append((lid, 0.0, 0, ""))
            continue
        contrib = 0.0
        reasons = []
        seen_neighbors = set()
        for nbr in G.neighbors(lid):
            if nbr in seen_neighbors:
                continue
            seen_neighbors.add(nbr)
            edge = G[lid][nbr]
            i_j = base_intent.get(nbr, 0.1)
            decayed = i_j * float(np.exp(-decay_lambda * edge["age_days"]))
            c_val = edge["weight"] * decayed
            contrib += c_val
            reasons.append(f"{edge['rel_type']}:{nbr}")
        records.append((lid, round(min(contrib, 3.0), 4), len(seen_neighbors), ";".join(reasons[:3])))

    out_df = pd.DataFrame(records, columns=["lead_id", "graph_intent_score", "connected_consented_nodes", "top_graph_paths"])
    out_path = PROCESSED_DOMAINS["account_graph"] / "graph_intent_scores.csv"
    out_df.to_csv(out_path, index=False)

    summary = {
        "generated_at": utc_now_iso(),
        "total_consented_edges_used": int(len(eligible)),
        "graph_nodes": int(G.number_of_nodes()),
        "graph_edges": int(G.number_of_edges()),
        "leads_with_nonzero_graph_intent": int((out_df["graph_intent_score"] > 0).sum()),
        "mean_graph_intent_when_connected": round(
            float(out_df.loc[out_df["connected_consented_nodes"] > 0, "graph_intent_score"].mean() or 0.0), 4
        ),
        "decay_lambda": decay_lambda,
        "neo4j_configured": bool(os.getenv("NEO4J_URI") and os.getenv("NEO4J_PASSWORD")),
        "cypher_import_statements": CYPHER_IMPORT_STATEMENTS,
        "cypher_intent_query": CYPHER_INTENT_QUERY.strip(),
    }
    write_json(ARTIFACT_DOMAINS["lead_scoring"] / "graph_intent_summary.json", summary)
    logger.info(
        "Computed Account-Graph Intent (%d consented edges, %d nodes, %d leads boosted).",
        summary["total_consented_edges_used"],
        summary["graph_nodes"],
        summary["leads_with_nonzero_graph_intent"],
    )
    return summary


def sync_to_neo4j_if_configured(limit: int = 5000) -> Dict[str, Any]:
    """Optional Neo4j live Bolt driver import when NEO4J_URI and NEO4J_PASSWORD are set."""
    uri = os.getenv("NEO4J_URI", "").strip()
    user = os.getenv("NEO4J_USER", "neo4j").strip()
    pwd = os.getenv("NEO4J_PASSWORD", "").strip()
    if not uri or not pwd or pwd == "changeme":
        return {"status": "skipped_local_fallback", "reason": "NEO4J_URI/NEO4J_PASSWORD not configured; local NetworkX graph active."}

    from neo4j import GraphDatabase

    rel_df = pd.read_csv(PROCESSED_DOMAINS["account_graph"] / "relationships_clean.csv")
    eligible = rel_df[rel_df["eligible_for_graph"] == True].head(limit)
    rows = eligible.to_dict(orient="records")
    driver = GraphDatabase.driver(uri, auth=(user, pwd))
    try:
        with driver.session() as session:
            for stmt in CYPHER_IMPORT_STATEMENTS[:2]:
                session.run(stmt)
            session.run(CYPHER_IMPORT_STATEMENTS[2], rows=rows)
        return {"status": "synced", "edges_imported": len(rows)}
    finally:
        driver.close()


if __name__ == "__main__":
    compute_graph_intent_scores()
