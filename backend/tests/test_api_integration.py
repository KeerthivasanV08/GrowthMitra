"""Comprehensive FastAPI + Database + ML + Consent integration tests for GrowthMitra."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base, get_db
from app.main import create_app
from scripts.seed_db import seed_if_empty


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_growthmitra.db"
    test_engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSession = sessionmaker(bind=test_engine, autocommit=False, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=test_engine)

    with TestingSession() as db:
        seed_if_empty(db)

    app = create_app()

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc


def test_health_ready_and_cors(client: TestClient) -> None:
    h = client.get("/api/v1/health")
    assert h.status_code == 200
    assert h.json()["success"] is True

    r = client.get("/api/v1/ready")
    assert r.status_code == 200
    assert r.json()["data"]["database"] == "connected"
    assert r.json()["data"]["ml"]["lead_scoring_lgbm"] == "ready"

    opt = client.options(
        "/api/v1/leads",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
    )
    assert opt.status_code == 200
    assert opt.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_auth_login_and_invalid_password(client: TestClient) -> None:
    bad = client.post("/api/v1/auth/login", json={"email": "lakshmi@ananyahandicrafts.example", "password": "wrong"})
    assert bad.status_code == 401
    assert bad.json()["success"] is False
    assert bad.json()["error"]["code"] == "UNAUTHORIZED"

    good = client.post("/api/v1/auth/login", json={"email": "lakshmi@ananyahandicrafts.example", "password": "growthmitra-demo-pass"})
    assert good.status_code == 200
    token = good.json()["data"]["accessToken"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["data"]["role"] == "owner"


def test_workflow_a_and_b_leads_crud_and_ml_scoring(client: TestClient) -> None:
    # Create persistent lead
    create_res = client.post(
        "/api/v1/leads",
        json={
            "name": "Meenakshi Traders",
            "phone": "+91 98400 77777",
            "requirement": "Need quotation for 30 brass lamps bulk order",
            "source": "WhatsApp",
            "location": "Madurai",
            "language": "Tamil",
            "consentStatus": "granted",
            "budgetRange": "₹30,000–50,000",
        },
    )
    assert create_res.status_code == 201
    lead = create_res.json()["data"]
    lead_id = lead["id"]

    # Fetch back and verify persistence
    fetched = client.get(f"/api/v1/leads/{lead_id}")
    assert fetched.status_code == 200
    assert fetched.json()["data"]["name"] == "Meenakshi Traders"

    # Update status & note
    upd = client.patch(f"/api/v1/leads/{lead_id}", json={"status": "qualified"})
    assert upd.status_code == 200
    assert upd.json()["data"]["status"] == "qualified"

    # Score via real LightGBM + Fit/Intent/Confidence service
    sc = client.post(f"/api/v1/intelligence/leads/{lead_id}/score")
    assert sc.status_code == 200
    sc_data = sc.json()["data"]
    assert sc_data["scoringStatus"] == "scored"
    assert 0 <= sc_data["fitScore"] <= 100
    assert 0 <= sc_data["intentScore"] <= 100
    assert 0 <= sc_data["confidence"] <= 100
    assert "reasons" in sc_data


def test_workflow_c_and_g_consent_revocation_blocks_messaging_and_audits(client: TestClient) -> None:
    # Revoke consent on lead-1 (Karthik Raja)
    upd = client.patch("/api/v1/compliance/consents/con-1", json={"status": "withdrawn"})
    assert upd.status_code == 200

    # Pre-flight must return Blocked
    pf = client.post(
        "/api/v1/compliance/preflight",
        json={"consentStatus": "withdrawn", "channel": "whatsapp", "messagesLast7Days": 0, "hourOfDay": 14, "suppressed": True},
    )
    assert pf.status_code == 200
    assert pf.json()["data"]["decision"] == "Blocked"

    # Attempting to send message or approve follow-up for lead-1 MUST return 403
    send_res = client.post("/api/v1/leads/lead-1/conversation", json={"body": "Promo offer!", "sender": "owner"})
    assert send_res.status_code == 403
    assert send_res.json()["success"] is False

    app_res = client.post("/api/v1/follow-ups/fu-1/approve")
    assert app_res.status_code == 403

    # Audit log must record blocked events
    logs = client.get("/api/v1/compliance/audit-log").json()["data"]
    assert any(row["decision"] == "Blocked" for row in logs)


def test_workflow_d_e_f_content_campaigns_analytics_and_supporting(client: TestClient) -> None:
    # Content generation with excessive 80% discount must flag needs_review
    gen = client.post(
        "/api/v1/content/generate",
        json={
            "objective": "Festive offer",
            "productId": "p-1",
            "audience": "Families",
            "platform": "WhatsApp",
            "language": "Tanglish",
            "tone": "Warm",
            "format": "Caption",
            "offerText": "80% off today only",
        },
    )
    assert gen.status_code == 201
    items = gen.json()["data"]
    assert len(items) == 3
    offer_item = next(x for x in items if x["angle"] == "offer")
    assert offer_item["claimStatus"] == "needs_review"

    # Create campaign
    cmp_res = client.post(
        "/api/v1/campaigns",
        json={
            "name": "Spring Craft Fair",
            "objective": "generate_enquiries",
            "status": "active",
            "audienceSize": 18,
            "eligible": 14,
            "blocked": 2,
            "missingConsent": 2,
            "budget": 10000,
            "startDate": "2026-12-15",
            "endDate": "2026-12-30",
            "channels": ["WhatsApp"],
            "language": "Tamil",
            "holdoutPct": 20,
        },
    )
    assert cmp_res.status_code == 201
    cmp_id = cmp_res.json()["data"]["id"]
    assert client.get(f"/api/v1/campaigns/{cmp_id}").status_code == 200

    # Dashboard & Analytics with date range
    dash = client.get("/api/v1/analytics/dashboard")
    assert dash.status_code == 200
    assert dash.json()["data"]["kpis"]["totalLeads"] >= 18

    ov = client.get("/api/v1/analytics/overview?days=30")
    assert ov.status_code == 200
    assert ov.json()["data"]["daysWindow"] == 30

    # Planner, Catalogue, Brand, Copilot, Settings
    assert client.get("/api/v1/planner/posts").status_code == 200
    assert client.get("/api/v1/catalogue/products").status_code == 200
    assert client.get("/api/v1/brand").status_code == 200
    assert client.get("/api/v1/copilot/plan").status_code == 200
    assert client.get("/api/v1/settings").status_code == 200
