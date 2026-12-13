"""Product Catalogue CRUD endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import Product, utc_iso
from app.schemas.contracts import ProductCreateRequest, ProductUpdateRequest
from app.services.serializers import serialize_product

router = APIRouter(prefix="/catalogue", tags=["Catalogue"])


@router.get("/products")
def list_products(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    rows = db.query(Product).order_by(Product.created_at.desc()).all()
    return ok_response([serialize_product(r) for r in rows])


@router.post("/products", status_code=201)
def create_product(
    body: ProductCreateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    prod = Product(
        id=f"p-{uuid.uuid4().hex[:8]}",
        business_id="biz-1",
        name=body.name.strip(),
        category=body.category.strip(),
        price=body.price,
        stock=body.stock,
        approved_claims=body.approvedClaims,
        prohibited_claims=body.prohibitedClaims,
        discount_limit_pct=body.discountLimitPct,
        min_margin_pct=body.minMarginPct,
        active=body.active,
        created_at=utc_iso(),
    )
    db.add(prod)
    db.commit()
    db.refresh(prod)
    return ok_response(serialize_product(prod), message="Product added")


@router.patch("/products/{product_id}")
def update_product(
    product_id: str,
    body: ProductUpdateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    prod = db.query(Product).filter(Product.id == product_id).first()
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found")
    patch = body.model_dump(exclude_unset=True)
    field_map = {
        "approvedClaims": "approved_claims",
        "prohibitedClaims": "prohibited_claims",
        "discountLimitPct": "discount_limit_pct",
        "minMarginPct": "min_margin_pct",
    }
    for k, v in patch.items():
        setattr(prod, field_map.get(k, k), v)
    db.commit()
    db.refresh(prod)
    return ok_response(serialize_product(prod), message="Product updated")
