"""Brand-grounded Content Studio endpoints with ML novelty & deterministic claim checks."""

from __future__ import annotations

import re
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import BrandStory, Business, GeneratedContent, Product, utc_iso
from app.schemas.contracts import ContentGenerateRequest, ContentUpdateRequest
from app.services.ml_service import compute_content_novelty
from app.services.serializers import serialize_content

router = APIRouter(prefix="/content", tags=["Content Studio"])


@router.get("")
def list_generated_content(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    rows = db.query(GeneratedContent).order_by(GeneratedContent.created_at.desc()).limit(12).all()
    return ok_response([serialize_content(r) for r in rows])


@router.post("/generate", status_code=201)
def generate_content(
    body: ContentGenerateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    biz = db.query(Business).first()
    prod = db.query(Product).filter(Product.id == body.productId).first() or db.query(Product).first()
    story = db.query(BrandStory).first()
    if not biz or not prod:
        raise HTTPException(status_code=400, detail="Business profile and at least one product are required for grounded generation.")

    offer = (body.offerText or "").strip()
    pct_match = re.search(r"(\d{1,3})\s*%", offer)
    req_pct = float(pct_match.group(1)) if pct_match else 0.0
    discount_violated = req_pct > prod.discount_limit_pct
    combined_req = f"{offer} {body.instructions or ''}".lower()
    prohibited_hit = next((c for c in prod.prohibited_claims if c.lower() in combined_req), None)

    story_text = story.summary if story else f"{biz.name} crafts quality products in {biz.location}."
    story_captions = {
        "English": f"{story_text} Featuring {prod.name} (₹{int(prod.price)}) tailored for {body.audience}.",
        "Tamil": f"{biz.name} ({biz.location}) — {prod.name} (₹{int(prod.price)}). எங்கள் கைவினைக் கலைஞர்களின் பாரம்பரிய உருவாக்கம்.",
        "Hindi": f"{biz.name} की ओर से {prod.name} (₹{int(prod.price)}) — कारीगरों की सच्ची मेहनत और परंपरा।",
        "Tanglish": f"{biz.location} workshop la irundhu {prod.name} (₹{int(prod.price)}) — {prod.approved_claims[0] if prod.approved_claims else 'hand-crafted'}.",
        "Hinglish": f"{biz.name} ka {prod.name} (₹{int(prod.price)}) — {prod.approved_claims[0] if prod.approved_claims else 'artisan crafted'}, {body.audience} ke liye.",
    }
    story_caption = story_captions.get(body.language, story_captions["English"])
    offer_caption = (
        f"{body.objective} ({body.tone}): {prod.name} at ₹{int(prod.price)}. "
        f"{offer or f'Bulk discount permitted up to {int(prod.discount_limit_pct)}%.'}"
    )
    edu_caption = (
        f"Buyer checklist for {body.audience}: compare build, weight, and origin before ordering {prod.name}. "
        f"Verified facts: {'; '.join(prod.approved_claims)}."
    )

    specs = [
        (
            "story",
            f"{prod.name}: crafted in {biz.location}",
            story_caption,
            f"Message us on WhatsApp for {body.platform} catalogue",
            "verified" if prod.stock > 0 else "needs_review",
            [
                {"text": prod.approved_claims[0] if prod.approved_claims else "Catalogue specification", "status": "verified"},
                {"text": f"Brand story: {story.title}" if story else "Business profile grounded", "status": "verified"},
            ],
        ),
        (
            "offer",
            f"{prod.name} — {offer}" if offer else f"{prod.name} seasonal slots",
            offer_caption,
            "Reserve workshop order slots on WhatsApp",
            "needs_review" if (discount_violated or prohibited_hit or prod.stock == 0) else "verified",
            [
                {"text": f"Catalogue price ₹{int(prod.price)} (stock: {prod.stock})", "status": "verified" if prod.stock > 0 else "price_mismatch"},
                {
                    "text": offer or f"Max discount limit {int(prod.discount_limit_pct)}%",
                    "status": "discount_limit" if discount_violated else ("unsupported" if prohibited_hit else "verified"),
                },
            ],
        ),
        (
            "educational",
            f"How to evaluate authentic {prod.category}",
            edu_caption,
            "Save this checklist & enquire on WhatsApp",
            "needs_review" if prohibited_hit else "verified",
            [
                {"text": prod.approved_claims[0] if prod.approved_claims else "Approved workshop craft note", "status": "verified"},
                *([{"text": f"Prohibited claim flagged: {prohibited_hit}", "status": "unsupported"}] if prohibited_hit else []),
            ],
        ),
    ]

    created_rows = []
    now = utc_iso()
    # Replace prior unapproved batch cleanly while keeping approved items
    db.query(GeneratedContent).filter(GeneratedContent.approved == False).delete()
    for angle, headline, caption, cta, cstatus, claims in specs:
        nov = compute_content_novelty(caption)
        item = GeneratedContent(
            id=f"gc-{uuid.uuid4().hex[:8]}",
            business_id=biz.id,
            angle=angle,
            headline=headline,
            caption=caption,
            cta=cta,
            language=body.language,
            novelty_score=nov["noveltyScore"],
            similarity_pct=nov["similarityPct"],
            claim_status=cstatus,
            claims_json=claims,
            ai_disclosure=f"AI-assisted draft grounded in {biz.name} brand & catalogue; requires owner review.",
            approved=False,
            created_at=now,
        )
        db.add(item)
        created_rows.append(item)

    db.commit()
    for r in created_rows:
        db.refresh(r)
    return ok_response([serialize_content(r) for r in created_rows], message="Generated 3 grounded drafts")


@router.patch("/{content_id}")
def update_content(
    content_id: str,
    body: ContentUpdateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    item = db.query(GeneratedContent).filter(GeneratedContent.id == content_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Content draft not found")
    patch = body.model_dump(exclude_unset=True)
    for k, v in patch.items():
        setattr(item, k, v)
    if "caption" in patch:
        nov = compute_content_novelty(item.caption)
        item.novelty_score = nov["noveltyScore"]
        item.similarity_pct = nov["similarityPct"]
    db.commit()
    db.refresh(item)
    return ok_response(serialize_content(item), message="Content draft updated")
