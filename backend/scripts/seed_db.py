"""Idempotent database initializer and realistic MSME seed script."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.base import Base, SessionLocal, engine
from app.models.entities import (
    AccountEdge,
    AccountGroup,
    AuditLog,
    BrandStory,
    Business,
    Campaign,
    ConsentRecord,
    ConversationMessage,
    FollowUp,
    GeneratedContent,
    Interaction,
    Lead,
    PlannerPost,
    Product,
    Sale,
    User,
)


def _ago(days: float) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _ahead_date(days: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%d")


def init_schema() -> None:
    Base.metadata.create_all(bind=engine)


def seed_if_empty(db: Session) -> bool:
    if db.query(Business).first() is not None:
        return False

    biz_id = "biz-1"
    db.add(
        User(
            id="user-1",
            email="lakshmi@ananyahandicrafts.example",
            full_name="Lakshmi Sundaram",
            role="owner",
            hashed_password=hash_password("growthmitra-demo-pass"),
            active=True,
        )
    )
    db.add(
        Business(
            id=biz_id,
            name="Ananya Handicrafts",
            type="Handicrafts and local products",
            location="Madurai, Tamil Nadu",
            primary_language="Tamil",
            secondary_languages=["English", "Tanglish"],
            owner_name="Lakshmi",
            extra_profile={
                "tone": "Warm, artisan-proud, honest and respectful",
                "targetAudience": "South Indian wedding planners, boutique owners, corporate gifting buyers & families",
                "wordsToUse": ["hand-crafted", "Madurai workshop", "artisan-made", "custom engraving", "transparent billing"],
                "wordsToAvoid": ["cheap", "guaranteed 100% cure", "antique certified", "lowest price in India"],
                "localExpressions": ["Vanakkam", "Nandri", "Ungalukku pudicha maadhiri", "Kalyana gift hampers"],
                "honorifics": ["Sir / Madam", "Ji", "Avargal"],
            },
            settings_json={
                "quietHoursStart": "21:00",
                "quietHoursEnd": "08:00",
                "weeklyFrequencyCap": 3,
                "requireOwnerApprovalFirstTime": True,
                "notifyNewEnquiry": True,
                "notifyConsentWithdrawal": True,
                "notifyWeeklySummary": True,
                "teamMembers": [
                    {"id": "tm-1", "name": "Lakshmi Sundaram", "role": "Owner & Admin", "email": "lakshmi@ananyahandicrafts.example", "active": True},
                    {"id": "tm-2", "name": "Senthil Murugan", "role": "Sales & Follow-ups", "email": "senthil@ananyahandicrafts.example", "active": True},
                    {"id": "tm-3", "name": "Kavya Ramesh", "role": "Content & Social", "email": "kavya@ananyahandicrafts.example", "active": True},
                ],
            },
        )
    )

    products = [
        Product(id="p-1", business_id=biz_id, name="Brass Annam Lamp (large)", category="Brass lamps", price=2340, stock=42, approved_claims=["Hand-cast in Madurai workshop", "Traditional Annam (swan) design"], prohibited_claims=["antique", "pure brass guarantee"], discount_limit_pct=10, min_margin_pct=25, active=True),
        Product(id="p-2", business_id=biz_id, name="Handwoven Silk Cushion Cover", category="Textiles", price=680, stock=120, approved_claims=["Woven on handlooms in Sivagangai", "Silk-cotton blend"], prohibited_claims=["pure silk"], discount_limit_pct=15, min_margin_pct=30, active=True),
        Product(id="p-3", business_id=biz_id, name="Terracotta Jewellery Set", category="Jewellery", price=450, stock=85, approved_claims=["Hand-painted terracotta beads"], prohibited_claims=["waterproof", "allergy-free"], discount_limit_pct=20, min_margin_pct=35, active=True),
        Product(id="p-4", business_id=biz_id, name="Wooden Chess Board (rosewood)", category="Woodcraft", price=3200, stock=18, approved_claims=["Carved rosewood with custom engraving option"], prohibited_claims=["tournament grade"], discount_limit_pct=10, min_margin_pct=22, active=True),
        Product(id="p-5", business_id=biz_id, name="Chettinad Cotton Saree", category="Textiles", price=1850, stock=60, approved_claims=["Chettinad handloom weave"], prohibited_claims=["silk mark certified"], discount_limit_pct=12, min_margin_pct=28, active=True),
        Product(id="p-6", business_id=biz_id, name="Bamboo Storage Basket", category="Bamboo craft", price=380, stock=200, approved_claims=["Woven by artisan collective in Theni"], prohibited_claims=["waterproof"], discount_limit_pct=15, min_margin_pct=30, active=True),
        Product(id="p-7", business_id=biz_id, name="Jute Block-Print Tote Bag", category="Bags", price=290, stock=0, approved_claims=["Natural jute, block printed by hand"], prohibited_claims=["organic certified"], discount_limit_pct=15, min_margin_pct=30, active=False),
    ]
    db.add_all(products)

    leads = [
        Lead(id="lead-1", business_id=biz_id, customer_id="cust-1", name="Karthik Raja", phone="+91 98400 11201", requirement="Bulk brass lamps for wedding gift hampers (25 pcs)", source="WhatsApp", location="Madurai", language="Tamil", score=86, fit_score=82, intent_score=91, confidence=78, temperature="hot", status="qualified", owner="Lakshmi", consent_status="granted", budget_range="₹40,000–60,000", group_id="grp-1", last_interaction_at=_ago(0.2), created_at=_ago(6)),
        Lead(id="lead-2", business_id=biz_id, customer_id="cust-2", name="Meena Sundaram", phone="+91 94445 20302", requirement="Handwoven silk cushion covers for boutique", source="Instagram", location="Chennai", language="Tanglish", score=74, fit_score=80, intent_score=66, confidence=70, temperature="warm", status="contacted", owner="Lakshmi", consent_status="granted", budget_range="₹15,000–25,000", group_id="grp-2", last_interaction_at=_ago(1), created_at=_ago(9)),
        Lead(id="lead-3", business_id=biz_id, customer_id="cust-3", name="Arun Prasad", phone="+91 98765 33041", requirement="Corporate Diwali gift boxes (100 units)", source="Referral", location="Coimbatore", language="English", score=81, fit_score=76, intent_score=84, confidence=74, temperature="hot", status="contacted", owner="Lakshmi", consent_status="granted", budget_range="₹80,000+", group_id="grp-3", last_interaction_at=_ago(2), created_at=_ago(12)),
        Lead(id="lead-4", business_id=biz_id, customer_id="cust-4", name="Divya Krishnan", phone="+91 90031 45067", requirement="Terracotta jewellery for college fest stall", source="Facebook", location="Trichy", language="Tamil", score=58, fit_score=62, intent_score=55, confidence=48, temperature="warm", status="new", owner="Lakshmi", consent_status="granted", budget_range="₹8,000–12,000", group_id="grp-2", last_interaction_at=_ago(3), created_at=_ago(3)),
        Lead(id="lead-5", business_id=biz_id, customer_id="cust-5", name="Rahul Verma", phone="+91 98111 56489", requirement="Wooden chess boards, custom engraving", source="WhatsApp", location="Delhi", language="Hinglish", score=69, fit_score=71, intent_score=64, confidence=66, temperature="warm", status="contacted", owner="Lakshmi", consent_status="granted", budget_range="₹20,000–30,000", last_interaction_at=_ago(5), created_at=_ago(15)),
        Lead(id="lead-6", business_id=biz_id, customer_id="cust-6", name="Priya Mohan", phone="+91 99625 60917", requirement="Gift hamper enquiry, price list requested twice", source="Instagram", location="Madurai", language="Tamil", score=79, fit_score=74, intent_score=83, confidence=71, temperature="hot", status="new", owner="Lakshmi", consent_status="granted", budget_range="₹10,000–20,000", group_id="grp-1", last_interaction_at=_ago(0.5), created_at=_ago(1)),
        Lead(id="lead-7", business_id=biz_id, customer_id="cust-7", name="Suresh Kumar", phone="+91 94866 70123", requirement="Bamboo baskets for farm shop display", source="Walk-in", location="Theni", language="Tamil", score=44, fit_score=60, intent_score=32, confidence=40, temperature="cold", status="contacted", owner="Lakshmi", consent_status="granted", budget_range="₹5,000–8,000", last_interaction_at=_ago(14), created_at=_ago(21)),
        Lead(id="lead-8", business_id=biz_id, customer_id="cust-8", name="Anita Joseph", phone="+91 96334 80789", requirement="Hand-painted wall plates for cafe decor", source="Facebook", location="Kochi", language="English", score=63, fit_score=66, intent_score=58, confidence=55, temperature="warm", status="contacted", owner="Lakshmi", consent_status="expired", budget_range="₹12,000–18,000", last_interaction_at=_ago(8), created_at=_ago(18)),
        Lead(id="lead-9", business_id=biz_id, customer_id="cust-9", name="Vignesh S", phone="+91 97510 90234", requirement="Return gifts for housewarming (40 sets)", source="Referral", location="Sivagangai", language="Tanglish", score=71, fit_score=68, intent_score=72, confidence=62, temperature="warm", status="qualified", owner="Lakshmi", consent_status="granted", budget_range="₹25,000–35,000", group_id="grp-3", last_interaction_at=_ago(4), created_at=_ago(11)),
        Lead(id="lead-10", business_id=biz_id, customer_id="cust-10", name="Fatima Begum", phone="+91 93458 10345", requirement="Bulk enquiry: jute bags with block print", source="WhatsApp", location="Madurai", language="Tamil", score=77, fit_score=73, intent_score=79, confidence=68, temperature="hot", status="new", owner="Lakshmi", consent_status="missing", budget_range="₹30,000–45,000", last_interaction_at=_ago(0.1), created_at=_ago(0.2)),
        Lead(id="lead-11", business_id=biz_id, customer_id="cust-11", name="Ganesh Iyer", phone="+91 98407 20456", requirement="Bronze urli bowls for hotel lobby", source="Instagram", location="Madurai", language="English", score=55, fit_score=70, intent_score=40, confidence=52, temperature="unclear", status="contacted", owner="Lakshmi", consent_status="granted", budget_range="Unknown", last_interaction_at=_ago(10), created_at=_ago(13)),
        Lead(id="lead-12", business_id=biz_id, customer_id="cust-12", name="Deepa Nair", phone="+91 90251 30567", requirement="Chettinad cotton sarees, wholesale", source="Referral", location="Pudukkottai", language="Tamil", score=90, fit_score=88, intent_score=92, confidence=84, temperature="hot", status="qualified", owner="Lakshmi", consent_status="granted", budget_range="₹60,000+", group_id="grp-2", last_interaction_at=_ago(0.7), created_at=_ago(5)),
        Lead(id="lead-13", business_id=biz_id, customer_id="cust-13", name="Manoj Kumar", phone="+91 95977 40678", requirement="Enquiry about pricing, no reply after quotation", source="WhatsApp", location="Dindigul", language="Tamil", score=38, fit_score=55, intent_score=25, confidence=45, temperature="cold", status="lost", owner="Lakshmi", consent_status="granted", budget_range="₹6,000–9,000", last_interaction_at=_ago(25), created_at=_ago(30)),
        Lead(id="lead-14", business_id=biz_id, customer_id="cust-14", name="Sarala Devi", phone="+91 94431 50789", requirement="Kolam stencils and traditional decor", source="Facebook", location="Madurai", language="Tamil", score=67, fit_score=65, intent_score=66, confidence=58, temperature="warm", status="won", owner="Lakshmi", consent_status="granted", budget_range="₹18,000–22,000", last_interaction_at=_ago(6), created_at=_ago(16)),
        Lead(id="lead-15", business_id=biz_id, customer_id="cust-15", name="Vikram Singh", phone="+91 98993 60891", requirement="Marble inlay coasters for gifting company", source="Referral", location="Jaipur", language="Hindi", score=72, fit_score=69, intent_score=74, confidence=64, temperature="warm", status="new", owner="Lakshmi", consent_status="granted", budget_range="₹35,000–50,000", last_interaction_at=_ago(1.5), created_at=_ago(2)),
        Lead(id="lead-16", business_id=biz_id, customer_id="cust-16", name="Nithya Balaji", phone="+91 95001 70123", requirement="Silk thread bangles in bulk for online resell", source="Instagram", location="Chennai", language="Tanglish", score=61, fit_score=64, intent_score=57, confidence=50, temperature="warm", status="new", owner="Lakshmi", consent_status="granted", budget_range="₹10,000–15,000", last_interaction_at=_ago(2.5), created_at=_ago(4)),
        Lead(id="lead-17", business_id=biz_id, customer_id="cust-17", name="Mohan Das", phone="+91 94449 80234", requirement="Antique-style door handles restoration project", source="Walk-in", location="Madurai", language="Tamil", score=49, fit_score=58, intent_score=38, confidence=42, temperature="unclear", status="contacted", owner="Lakshmi", consent_status="withdrawn", budget_range="Unknown", last_interaction_at=_ago(9), created_at=_ago(20)),
        Lead(id="lead-18", business_id=biz_id, customer_id="cust-18", name="Rekha Sharma", phone="+91 98688 90456", requirement="Handicraft subscription box partnership", source="Referral", location="Bengaluru", language="English", score=83, fit_score=79, intent_score=85, confidence=76, temperature="hot", status="contacted", owner="Lakshmi", consent_status="granted", budget_range="₹70,000+", last_interaction_at=_ago(0.3), created_at=_ago(7)),
    ]
    db.add_all(leads)
    db.flush()

    db.add_all(
        [
            Interaction(id="int-1", lead_id="lead-1", type="message_received", direction="inbound", summary="Asked for quotation on 25 brass lamps", language="Tamil", at=_ago(0.2)),
            Interaction(id="int-2", lead_id="lead-1", type="message_sent", direction="outbound", summary="Quotation shared", language="Tamil", at=_ago(1.8)),
            Interaction(id="int-3", lead_id="lead-6", type="message_received", direction="inbound", summary="Requested price list (second time)", language="Tamil", at=_ago(0.5)),
            Interaction(id="int-4", lead_id="lead-10", type="message_received", direction="inbound", summary="New enquiry: jute bags with block print", language="Tamil", at=_ago(0.1)),
            Interaction(id="int-5", lead_id="lead-12", type="message_received", direction="inbound", summary="Asked for wholesale catalogue", language="Tamil", at=_ago(0.7)),
            Interaction(id="int-6", lead_id="lead-18", type="message_received", direction="inbound", summary="Replied to partnership proposal, wants a call", language="English", at=_ago(0.3)),
            Interaction(id="int-7", lead_id="lead-14", type="status_change", direction="internal", summary="Lead marked as won — ₹20,500 order", actor="Lakshmi", at=_ago(6)),
        ]
    )

    db.add_all(
        [
            ConsentRecord(id="con-1", lead_id="lead-1", contact_name="Karthik Raja", phone="+91 98400 11201", purpose="Marketing & quotes", channel="whatsapp", status="granted", granted_at=_ago(6), method="WhatsApp opt-in", policy_version="v1.2", evidence_ref="WA-OPTIN-88211"),
            ConsentRecord(id="con-2", lead_id="lead-2", contact_name="Meena Sundaram", phone="+91 94445 20302", purpose="Marketing & catalogue", channel="whatsapp", status="granted", granted_at=_ago(9), method="Instagram DM opt-in", policy_version="v1.2", evidence_ref="IG-OPTIN-10924"),
            ConsentRecord(id="con-3", lead_id="lead-6", contact_name="Priya Mohan", phone="+91 99625 60917", purpose="Pricing & offers", channel="whatsapp", status="granted", granted_at=_ago(1), method="WhatsApp double opt-in", policy_version="v1.2", evidence_ref="WA-OPTIN-89103"),
            ConsentRecord(id="con-4", lead_id="lead-8", contact_name="Anita Joseph", phone="+91 96334 80789", purpose="Marketing updates", channel="email", status="expired", granted_at=_ago(400), method="Web form checkbox", policy_version="v1.0", evidence_ref="WEB-FORM-3411"),
            ConsentRecord(id="con-5", lead_id="lead-10", contact_name="Fatima Begum", phone="+91 93458 10345", purpose="Service reply only", channel="whatsapp", status="missing", granted_at=None, method="Inbound enquiry only", policy_version="v1.2", evidence_ref="WA-INBOUND-9001"),
            ConsentRecord(id="con-6", lead_id="lead-17", contact_name="Mohan Das", phone="+91 94449 80234", purpose="Marketing updates", channel="whatsapp", status="withdrawn", granted_at=_ago(20), method="Walk-in card", policy_version="v1.2", withdrawn_at=_ago(8), evidence_ref="WA-STOP-7731"),
        ]
    )

    db.add_all(
        [
            FollowUp(id="fu-1", lead_id="lead-1", recommended_action="Share brass lamp custom packaging options", reason="Asked for quotation on 25 lamps 4 hours ago; high fit & intent.", status="awaiting_approval", fatigue_score=18, back_off_action="continue", language="Tamil", last_message_at=_ago(0.2), last_message="25 brass lamps price & packing details அனுப்ப முடியுமா?"),
            FollowUp(id="fu-2", lead_id="lead-6", recommended_action="Send updated festive price sheet", reason="Requested price list twice; quick response improves conversion.", status="pending", fatigue_score=24, back_off_action="continue", language="Tamil", last_message_at=_ago(0.5), last_message="Gift hamper price list இன்னொரு தடவை அனுப்புங்க."),
            FollowUp(id="fu-3", lead_id="lead-10", recommended_action="Reply to jute bag enquiry (service only — ask opt-in)", reason="Consent missing for marketing; reply strictly to product query.", status="awaiting_approval", fatigue_score=12, back_off_action="value_only", language="Tamil", last_message_at=_ago(0.1), last_message="Jute bags bulk order price எவ்வளவு?"),
            FollowUp(id="fu-4", lead_id="lead-7", recommended_action="Pause follow-ups and ask preference", reason="Low engagement over 14 days; avoid repeated nudges.", status="paused", fatigue_score=68, back_off_action="pause_ask", language="Tamil", last_message_at=_ago(14), last_message="பிறகு பார்க்கிறேன்."),
            FollowUp(id="fu-5", lead_id="lead-17", recommended_action="Do not contact — consent withdrawn", reason="Contact opted out via WhatsApp STOP.", status="suppressed", fatigue_score=95, back_off_action="stop_suppress", language="Tamil", last_message_at=_ago(9), last_message="STOP sending messages please."),
        ]
    )

    db.add_all(
        [
            ConversationMessage(id="m-1", lead_id="lead-1", sender="customer", body="வணக்கம், 25 பித்தளை அன்னம் விளக்குகளுக்கு மொத்த விலை எவ்வளவு?", language="Tamil", status="sent", at=_ago(1.9)),
            ConversationMessage(id="m-2", lead_id="lead-1", sender="owner", body="வணக்கம் கார்த்திக் சார், 25 விளக்குகளுக்கு 10% தள்ளுபடியுடன் ₹52,650 ஆகும்.", language="Tamil", status="sent", at=_ago(1.8)),
            ConversationMessage(id="m-3", lead_id="lead-1", sender="customer", body="25 brass lamps price & packing details அனுப்ப முடியுமா?", language="Tamil", status="sent", at=_ago(0.2)),
            ConversationMessage(id="m-4", lead_id="lead-6", sender="customer", body="Gift hamper price list இன்னொரு தடவை அனுப்புங்க.", language="Tamil", status="sent", at=_ago(0.5)),
            ConversationMessage(id="m-5", lead_id="lead-10", sender="customer", body="Jute bags bulk order price எவ்வளவு?", language="Tamil", status="sent", at=_ago(0.1)),
        ]
    )

    db.add_all(
        [
            BrandStory(id="bs-1", business_id=biz_id, title="Three generations at the brass workshop", summary="How Lakshmi’s family workshop in Madurai has cast traditional Annam lamps since 1978, and why each piece still goes through hand-polishing."),
            BrandStory(id="bs-2", business_id=biz_id, title="The artisan collective in Theni", summary="Meet the 14 women who weave the bamboo baskets, and how fair seasonal pricing keeps the craft alive."),
            BrandStory(id="bs-3", business_id=biz_id, title="Chettinad threads", summary="The story behind sourcing Chettinad sarees directly from two family-run handlooms in Pudukkottai."),
        ]
    )

    db.add_all(
        [
            GeneratedContent(
                id="gc-1", business_id=biz_id, angle="story", headline="The lamp that takes four hands to finish",
                caption="Our Annam lamps pass through four pairs of hands before they reach your doorstep — casting, filing, polishing, and the final oil test. The same workshop in Madurai has done this since 1978.",
                cta="Message us on WhatsApp for the festive catalogue", language="English", novelty_score=78, similarity_pct=22, claim_status="verified",
                claims_json=[{"text": "Workshop operating since 1978", "status": "verified"}, {"text": "Four-stage handcrafting process", "status": "verified"}],
                ai_disclosure="Drafted with AI assistance from verified Madurai brand story.", approved=True,
            ),
            GeneratedContent(
                id="gc-2", business_id=biz_id, angle="offer", headline="Pongal hampers: early-bird bulk pricing",
                caption="Book your Pongal gift hampers and get 10% off bulk orders of 20 or more pieces. Hand-woven cushion covers, terracotta sets and brass lamps.",
                cta="Reserve your hamper slots this week", language="Tanglish", novelty_score=55, similarity_pct=41, claim_status="needs_review",
                claims_json=[{"text": "10% off on 20+ pieces", "status": "verified"}, {"text": "Early bookings deadline", "status": "price_mismatch"}],
                ai_disclosure="Drafted with AI assistance; verify offer dates before publishing.", approved=False,
            ),
        ]
    )

    db.add_all(
        [
            PlannerPost(id="post-1", business_id=biz_id, date=_ahead_date(1), time="10:30", platform="instagram", pillar="brand_story", angle="Workshop heritage: the four-hand lamp process", language="English", status="approved", caption_preview="Our Annam lamps pass through four pairs of hands before they reach you…", verified_event=False),
            PlannerPost(id="post-2", business_id=biz_id, date=_ahead_date(2), time="17:00", platform="whatsapp", pillar="offer", angle="Pongal hamper early-bird booking", language="Tamil", status="draft", caption_preview="பொங்கல் பரிசு மூட்டைகள் — முன்பதிவு தள்ளி வைக்காதீர்கள்!", verified_event=False),
            PlannerPost(id="post-3", business_id=biz_id, date=_ahead_date(4), time="18:30", platform="facebook", pillar="product", angle="Terracotta jewellery festive sets", language="Tanglish", status="draft", caption_preview="Festive terracotta sets — hand-painted, light to wear…", verified_event=True),
        ]
    )

    c1 = Campaign(
        id="cmp-1", business_id=biz_id, name="Pongal Gift Hampers 2027", objective="increase_sales", status="active",
        audience_size=412, eligible=336, blocked=31, missing_consent=45, budget=25000, spend=11400,
        start_date=_ago(10)[:10], end_date=_ahead_date(11), channels=["WhatsApp", "SMS"], language="Tamil", holdout_pct=15,
        treatment_conversions=34, holdout_conversions=4, attributed_conversions=38, offline_conversions=12,
        lift_estimate_pct=41, lift_ci=[12, 74], measurement_status="sufficient",
        variants_json=[{"id": "v-1", "text": "Pongal special: hand-picked gift hampers from our Madurai workshop.", "claimStatus": "verified"}],
    )
    c2 = Campaign(
        id="cmp-2", business_id=biz_id, name="Weekend Wholesale Catalogue Drop", objective="generate_enquiries", status="active",
        audience_size=188, eligible=150, blocked=12, missing_consent=26, budget=8000, spend=5200,
        start_date=_ago(5)[:10], end_date=_ahead_date(2), channels=["WhatsApp"], language="Tanglish", holdout_pct=20,
        treatment_conversions=11, holdout_conversions=3, attributed_conversions=14, offline_conversions=3,
        lift_estimate_pct=18, lift_ci=[-9, 52], measurement_status="insufficient",
        variants_json=[{"id": "v-2", "text": "New wholesale rate list is out. Reply CATALOGUE on WhatsApp.", "claimStatus": "verified"}],
    )
    db.add_all([c1, c2])
    db.flush()

    db.add_all(
        [
            Sale(id="s-1", lead_id="lead-14", campaign_id="cmp-1", amount=20500, attribution_method="owner_confirmed", at=_ago(6)),
            Sale(id="s-2", lead_id="lead-1", campaign_id="cmp-1", amount=58500, attribution_method="coupon_code", at=_ago(0.6)),
            Sale(id="s-3", lead_id="lead-12", campaign_id="cmp-1", amount=46250, attribution_method="click_to_chat", at=_ago(1.2)),
            Sale(id="s-4", lead_id="lead-3", campaign_id="cmp-2", amount=82000, attribution_method="owner_confirmed", at=_ago(2)),
        ]
    )

    db.add_all(
        [
            AccountGroup(id="grp-1", name="Raja Family Wedding", group_type="household", members_json=["lead-1", "lead-6"]),
            AccountGroup(id="grp-2", name="Tamil Nadu Boutique Collective", group_type="organisation", members_json=["lead-2", "lead-4", "lead-12"]),
            AccountGroup(id="grp-3", name="Coimbatore Corporate Referrals", group_type="referral", members_json=["lead-3", "lead-9"]),
        ]
    )
    db.add_all(
        [
            AccountEdge(id="ed-1", from_entity="grp-1", to_entity="lead-1", relationship="Primary family coordinator", evidence_confidence="high", consented=True),
            AccountEdge(id="ed-2", from_entity="grp-1", to_entity="lead-6", relationship="Same household gift enquiry", evidence_confidence="medium", consented=True),
            AccountEdge(id="ed-3", from_entity="grp-2", to_entity="lead-12", relationship="Wholesale boutique buyer", evidence_confidence="high", consented=True),
            AccountEdge(id="ed-4", from_entity="grp-3", to_entity="lead-3", relationship="Referred by past corporate client", evidence_confidence="high", consented=True),
        ]
    )
    db.add_all(
        [
            AuditLog(id="al-1", actor="System", action="Message blocked", entity="Mohan Das (WhatsApp)", decision="Blocked", reason="Consent withdrawn on record; suppression rule applied.", at=_ago(8)),
            AuditLog(id="al-2", actor="System", action="Campaign send filtered", entity="Pongal Gift Hampers 2027", decision="Blocked", reason="45 contacts missing marketing consent; excluded.", at=_ago(3)),
            AuditLog(id="al-3", actor="Lakshmi", action="Consent granted", entity="Karthik Raja (WhatsApp)", decision="Allowed", reason="Opt-in evidence WA-OPTIN-88211 verified.", at=_ago(6)),
        ]
    )

    db.commit()
    return True


if __name__ == "__main__":
    init_schema()
    with SessionLocal() as session:
        seeded = seed_if_empty(session)
        print("Database initialized.", "Seeded demo records." if seeded else "Existing records preserved.")
