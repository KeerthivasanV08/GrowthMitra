"""Authentication endpoints (register, login, profile)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import (
    create_access_token,
    get_current_actor,
    hash_password,
    verify_password,
)
from app.db.base import get_db
from app.models.entities import User
from app.schemas.contracts import LoginRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == body.email.lower().strip()).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered.")
    user = User(
        id=f"user-{uuid.uuid4().hex[:8]}",
        email=body.email.lower().strip(),
        full_name=body.fullName.strip(),
        role="owner",
        hashed_password=hash_password(body.password),
        active=True,
    )
    db.add(user)
    db.commit()
    token = create_access_token(user.id, role=user.role, extra={"email": user.email, "name": user.full_name})
    return ok_response(
        {"accessToken": token, "tokenType": "bearer", "user": {"id": user.id, "email": user.email, "fullName": user.full_name, "role": user.role}},
        message="Account created",
    )


@router.post("/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower().strip()).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    token = create_access_token(user.id, role=user.role, extra={"email": user.email, "name": user.full_name})
    return ok_response(
        {"accessToken": token, "tokenType": "bearer", "user": {"id": user.id, "email": user.email, "fullName": user.full_name, "role": user.role}},
        message="Authenticated successfully",
    )


@router.get("/me")
def me(actor=Depends(get_current_actor)):
    return ok_response(actor, message="Current actor")
