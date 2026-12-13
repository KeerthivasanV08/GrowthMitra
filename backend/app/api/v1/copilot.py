"""Growth Copilot onboarding & personalized action plan endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import Business, ConsentRecord, Lead, Product

router = APIRouter(prefix="/copilot", tags=["Growth Copilot"])


@router.get("/plan")
def get_copilot_plan(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    biz = db.query(Business).first()
    leads = db.query(Lead).all()
    consents = db.query(ConsentRecord).all()
    products = db.query(Product).all()

    unanswered = sum(1 for l in leads if l.status == "new")
    missing_con = sum(1 for c in consents if c.status == "missing")
    return ok_response(
        {
            "businessName": biz.name if biz else "GrowthMitra MSME",
            "location": biz.location if biz else "",
            "catalogueCount": len(products),
            "steps": [
                {"step": "1. Improve first-response time", "detail": f"Reply to {unanswered} unanswered enquiries in Follow-up Assistant.", "to": "/follow-ups"},
                {"step": "2. Complete consent records", "detail": f"Record opt-in proof for {missing_con} contacts missing marketing consent.", "to": "/compliance"},
                {"step": "3. Organise lead pipeline", "detail": f"Review Fit, Intent & Confidence tiers for {len(leads)} active leads.", "to": "/intelligence"},
                {"step": "4. Prepare differentiated content", "detail": f"Draft {biz.primary_language if biz else 'Tamil'} craft stories grounded in your {len(products)} catalogue items.", "to": "/content"},
                {"step": "5. Launch a small measurable campaign", "detail": "Use a 20% randomized holdout group to verify real incremental sales.", "to": "/campaigns"},
            ],
        }
    )
