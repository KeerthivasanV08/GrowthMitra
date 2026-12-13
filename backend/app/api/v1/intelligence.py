"""AI Lead Intelligence, Account-Graph, and Fairness endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import AccountEdge, AccountGroup, Interaction, Lead
from app.services.ml_service import score_lead_features
from app.services.serializers import serialize_lead

router = APIRouter(prefix="/intelligence", tags=["Lead Intelligence"])


@router.post("/leads/{lead_id}/score")
def score_lead(lead_id: str, db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    interactions = db.query(Interaction).filter(Interaction.lead_id == lead_id).all()
    inbound_cnt = sum(1 for i in interactions if i.direction == "inbound")
    res = score_lead_features(serialize_lead(lead), len(interactions), inbound_cnt)

    if res.get("scoringStatus") == "scored":
        lead.score = res["score"]
        lead.fit_score = res["fitScore"]
        lead.intent_score = res["intentScore"]
        lead.confidence = res["confidence"]
        lead.temperature = res["temperature"]
        db.commit()
        db.refresh(lead)

    return ok_response({"lead": serialize_lead(lead), **res}, message="Lead intelligence computed")


@router.get("/leads/{lead_id}/reasons")
def lead_score_reasons(lead_id: str, db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    interactions = db.query(Interaction).filter(Interaction.lead_id == lead_id).all()
    inbound_cnt = sum(1 for i in interactions if i.direction == "inbound")
    res = score_lead_features(serialize_lead(lead), len(interactions), inbound_cnt)
    if res.get("scoringStatus") != "scored":
        return ok_response(
            {
                "fit": ["Model unavailable — displaying stored Fit score."],
                "intent": ["Model unavailable — displaying stored Intent score."],
                "confidence": ["Model unavailable — unable to refresh confidence."],
                "top": [{"code": "model_unavailable", "explanation": res.get("message", "Model not loaded")}],
            }
        )
    return ok_response(res["reasons"])


@router.get("/account-graph")
def account_graph(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    groups = db.query(AccountGroup).all()
    edges = db.query(AccountEdge).filter(AccountEdge.consented == True).all()
    return ok_response(
        {
            "groups": [
                {"id": g.id, "name": g.name, "type": g.group_type, "members": g.members_json}
                for g in groups
            ],
            "edges": [
                {
                    "from": e.from_entity,
                    "to": e.to_entity,
                    "relationship": e.relationship,
                    "evidenceConfidence": e.evidence_confidence,
                }
                for e in edges
            ],
        }
    )


@router.get("/fairness")
def fairness_slices(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    leads = db.query(Lead).all()
    slices = []
    for dim_label, attr in [("Language", "language"), ("Source", "source"), ("Locality", "location")]:
        buckets: dict[str, list[Lead]] = {}
        for l in leads:
            val = getattr(l, attr) or "Unknown"
            buckets.setdefault(val, []).append(l)
        for val, grp in buckets.items():
            avg_conf = round(sum(x.confidence for x in grp) / max(len(grp), 1))
            qual_pct = round(100 * sum(1 for x in grp if x.status in {"qualified", "won"}) / max(len(grp), 1))
            slices.append(
                {
                    "dimension": dim_label,
                    "value": val,
                    "leads": len(grp),
                    "avgConfidence": avg_conf,
                    "qualifiedPct": qual_pct,
                }
            )
    return ok_response(slices)
