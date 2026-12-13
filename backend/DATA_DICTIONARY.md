# GrowthMitra Data Dictionary

Covers all 21 synthetic primary datasets inside `backend/data/raw/synthetic/`.

## 1. `businesses.csv`

- **Purpose**: Registered Indian MSME profiles across industries, cities, languages, and budgets.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `business_id`
- **Foreign Keys**: None
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `business_id` | `str` | No | - | `BIZ_000001` |
| `tenant_id` | `str` | No | - | `TEN_000001` |
| `business_name` | `str` | No | - | `Veda Rajkot Kitchens` |
| `industry` | `str` | No | Boutique, Handicrafts, Coaching, Education, Clinic, Healthcare, D2C Food, Agriculture, Beauty, Electronics, Local Retail, Professional Services | `D2C Food` |
| `business_type` | `str` | Yes | - | `Sole Proprietorship` |
| `state` | `str` | No | - | `Gujarat` |
| `city` | `str` | Yes | - | `Rajkot` |
| `pincode` | `str` | Yes | - | `382786` |
| `preferred_language` | `str` | Yes | English, Hindi, Tamil, Tanglish, Hinglish | `Hindi` |
| `secondary_language` | `str` | Yes | - | `English` |
| `target_customer` | `str` | Yes | - | `Urban Health-Conscious Households` |
| `average_order_value` | `float` | Yes | - | `912.63` |
| `monthly_lead_volume` | `int` | Yes | - | `327` |
| `monthly_marketing_budget` | `float` | Yes | - | `32439.93` |
| `business_age_months` | `int` | Yes | - | `128` |
| `created_at` | `datetime` | No | - | `2024-03-13T22:00:50Z` |
| `data_source` | `str` | No | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 2. `products.csv`

- **Purpose**: MSME product and service catalogue with pricing, margin, stock, and deterministic claim rules.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `product_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `product_id` | `str` | No | - | `PRD_000001` |
| `tenant_id` | `str` | No | - | `TEN_016171` |
| `product_name` | `str` | No | - | `Value A2 Gir Cow Bilona Ghee` |
| `category` | `str` | Yes | - | `D2C Food` |
| `description` | `str` | Yes | - | `Value A2 Gir Cow Bilona Ghee curated for Urban Healt...` |
| `price` | `float` | No | - | `931.65` |
| `discount_allowed` | `bool` | Yes | - | `True` |
| `maximum_discount_percentage` | `float` | Yes | - | `14.4` |
| `minimum_margin` | `float` | Yes | - | `14.2` |
| `available_stock` | `int` | Yes | - | `137` |
| `approved_claims` | `str` | Yes | - | `FSSAI licensed kitchen` |
| `prohibited_claims` | `str` | Yes | - | `Clinically cures cholesterol` |
| `product_language` | `str` | Yes | - | `Hindi` |
| `active` | `bool` | Yes | - | `True` |
| `created_at` | `datetime` | Yes | - | `2024-03-07T10:46:10Z` |
| `data_source` | `str` | No | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 3. `leads.csv`

- **Purpose**: Unified MSME lead records with source, language, budget, consent, and lifecycle status.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `lead_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `lead_id` | `str` | No | - | `LEAD_000001` |
| `tenant_id` | `str` | No | - | `TEN_021340` |
| `customer_id` | `str` | No | - | `CUST_000001` |
| `source` | `str` | No | WhatsApp, Instagram, Web Form, QR, Phone, Walk-in, Referral, CSV Import | `WhatsApp` |
| `industry` | `str` | Yes | Boutique, Handicrafts, Coaching, Education, Clinic, Healthcare, D2C Food, Agriculture, Beauty, Electronics, Local Retail, Professional Services | `Professional Services` |
| `locality` | `str` | Yes | - | `Panchavati` |
| `state` | `str` | Yes | - | `Maharashtra` |
| `pincode` | `str` | Yes | - | `411095` |
| `language` | `str` | Yes | English, Hindi, Tamil, Tanglish, Hinglish | `Hinglish` |
| `script` | `str` | Yes | Latin, Devanagari, Tamil, Mixed_Tamil_Latin, Mixed_Devanagari_Latin | `Latin` |
| `requirement` | `str` | Yes | - | `Looking for Website + WhatsApp Catalog Setup details...` |
| `budget_min` | `float` | Yes | - | `12758.42` |
| `budget_max` | `float` | Yes | - | `21751.23` |
| `assigned_to` | `str` | Yes | - | `OWN_DIVYA_340` |
| `created_at` | `datetime` | No | - | `2024-09-28T10:58:29Z` |
| `status` | `str` | No | new, contacted, qualified, won, lost, pending | `qualified` |
| `consent_status` | `str` | No | granted, withdrawn, not_granted | `not_granted` |
| `contacted_flag` | `bool` | Yes | - | `True` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 4. `customer_identity.csv`

- **Purpose**: Pseudonymized customer identity resolution table linking leads to identity match groups without raw PII.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `lead_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `lead_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `customer_id` | `str` | No | - | `CUST_000001` |
| `tenant_id` | `str` | No | - | `TEN_021340` |
| `lead_id` | `str` | No | - | `LEAD_000001` |
| `pseudonymous_identity_key` | `str` | No | - | `183dea821a6767ab490197c64106a8d1c05bbbd09dcb7db738d9...` |
| `identity_match_group` | `str` | No | - | `IDGRP_000001` |
| `identity_source` | `str` | Yes | - | `crm_exact_id` |
| `match_confidence` | `float` | Yes | - | `1.0` |
| `created_at` | `datetime` | Yes | - | `2024-09-28T10:58:29Z` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 5. `lead_events.csv`

- **Purpose**: Timestamped lead behavioural events (enquiries, price requests, quotations, purchases).
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `event_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `lead_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `event_id` | `str` | No | - | `LEV_000001` |
| `tenant_id` | `str` | No | - | `TEN_021340` |
| `lead_id` | `str` | No | - | `LEAD_000001` |
| `event_type` | `str` | No | enquiry, product_view, price_request, quotation_request, brochure_request, callback_request, appointment_request, referral, purchase, support_request | `product_view` |
| `event_source` | `str` | Yes | - | `WhatsApp` |
| `event_timestamp` | `datetime` | No | - | `2024-10-03T18:05:37Z` |
| `event_value` | `float` | Yes | - | `0.0` |
| `campaign_id` | `str` | Yes | - | `CAM_021340` |
| `event_metadata` | `str` | Yes | - | `{"channel":"WhatsApp","event":"product_view"}` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 6. `interactions.csv`

- **Purpose**: Inbound and outbound lead communication interactions with response latency and intent/sentiment.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `interaction_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `lead_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `interaction_id` | `str` | No | - | `INT_000001` |
| `tenant_id` | `str` | No | - | `TEN_021340` |
| `lead_id` | `str` | No | - | `LEAD_000001` |
| `interaction_type` | `str` | Yes | - | `incoming_call` |
| `direction` | `str` | No | inbound, outbound | `inbound` |
| `interaction_timestamp` | `datetime` | No | - | `2024-10-05T11:50:28Z` |
| `response_time_seconds` | `float` | Yes | - | `245.6` |
| `message_language` | `str` | Yes | English, Hindi, Tamil, Tanglish, Hinglish | `Hinglish` |
| `intent_label` | `str` | Yes | product_enquiry, price_enquiry, purchase_intent, appointment, support, defer, unsubscribe, general_information | `purchase_intent` |
| `sentiment_label` | `str` | Yes | positive, neutral, negative | `neutral` |
| `owner_id` | `str` | Yes | - | `OWN_DIVYA_340` |
| `channel` | `str` | Yes | WhatsApp, SMS, Email, Phone, Instagram, Web | `Instagram` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 7. `outcomes.csv`

- **Purpose**: Lead conversion outcomes (won/lost/pending) with contact treatment flags and propensity scores.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `outcome_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `lead_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `outcome_id` | `str` | No | - | `OUT_000001` |
| `tenant_id` | `str` | No | - | `TEN_021340` |
| `lead_id` | `str` | No | - | `LEAD_000001` |
| `outcome` | `str` | No | won, lost, pending | `pending` |
| `conversion_value` | `float` | Yes | - | `0.0` |
| `outcome_date` | `datetime` | Yes | - | `2024-10-01T10:58:29Z` |
| `contacted_flag` | `bool` | Yes | - | `True` |
| `contact_probability` | `float` | Yes | - | `0.5123` |
| `outcome_source` | `str` | Yes | - | `pipeline_open` |
| `label_timestamp` | `datetime` | No | - | `2024-10-01T21:58:29Z` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 8. `relationships.csv`

- **Purpose**: First-party consented entity relationships for Neo4j account-graph intent intelligence.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `relationship_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `source_entity_id` -> `leads.lead_id`, `target_entity_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `relationship_id` | `str` | No | - | `REL_000001` |
| `tenant_id` | `str` | No | - | `TEN_001021` |
| `source_entity_id` | `str` | No | - | `LEAD_030873` |
| `target_entity_id` | `str` | No | - | `LEAD_030886` |
| `relationship_type` | `str` | No | referred_by, member_of, same_household, associated_with, shared_link, organisation_member | `member_of` |
| `evidence_source` | `str` | Yes | - | `business_group_directory` |
| `evidence_timestamp` | `datetime` | Yes | - | `2025-01-07T07:18:36Z` |
| `confidence` | `float` | Yes | - | `0.702` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 9. `consent.csv`

- **Purpose**: Authoritative consent ledger tracking opt-in, purpose, channel, evidence, and withdrawals.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `consent_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `lead_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `consent_id` | `str` | No | - | `CON_000001` |
| `tenant_id` | `str` | No | - | `TEN_021340` |
| `lead_id` | `str` | No | - | `LEAD_000001` |
| `purpose` | `str` | No | marketing, transactional, appointment, service_notification | `service_notification` |
| `channel` | `str` | No | WhatsApp, SMS, Email, Phone, Instagram, Web | `WhatsApp` |
| `consent_status` | `str` | No | granted, withdrawn, not_granted | `not_granted` |
| `consent_timestamp` | `datetime` | Yes | - | `2024-09-28T11:23:41Z` |
| `consent_method` | `str` | Yes | - | `no_opt_in_recorded` |
| `evidence_reference` | `str` | Yes | - | `EVD_CON_000001_NO_OPT` |
| `withdrawal_timestamp` | `datetime` | Yes | - | `` |
| `policy_version` | `str` | Yes | - | `dpdp_india_v1.2` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 10. `audit_events.csv`

- **Purpose**: Immutable compliance and ML decision audit log.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `audit_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `audit_id` | `str` | No | - | `AUD_000001` |
| `tenant_id` | `str` | No | - | `TEN_021814` |
| `actor_id` | `str` | No | - | `POLICY_ENGINE_V1` |
| `actor_type` | `str` | Yes | - | `system_guardrail` |
| `action` | `str` | No | prediction, approval, override, send_attempt, send_blocked, consent_change, opt_out, model_inference, campaign_assignment | `prediction` |
| `entity_type` | `str` | Yes | - | `lead` |
| `entity_id` | `str` | No | - | `LEAD_013534` |
| `model_version` | `str` | Yes | - | `model_v1.0` |
| `reason_codes` | `str` | Yes | - | `fit_intent_confidence_scored` |
| `decision` | `str` | No | - | `allowed` |
| `timestamp` | `datetime` | No | - | `2025-12-02T08:21:24Z` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 11. `conversations.csv`

- **Purpose**: Multilingual and code-mixed MSME WhatsApp/channel message threads.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `message_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `lead_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `conversation_id` | `str` | No | - | `CONV_000001` |
| `message_id` | `str` | No | - | `MSG_000001` |
| `tenant_id` | `str` | No | - | `TEN_000039` |
| `lead_id` | `str` | No | - | `LEAD_024202` |
| `sender_type` | `str` | No | lead, business, agent | `lead` |
| `message_text` | `str` | No | - | `क्या आप पीतल दीया सेट के लिए यूपीआई और कार्ड दोनों प...` |
| `language` | `str` | Yes | English, Hindi, Tamil, Tanglish, Hinglish | `Hindi` |
| `script` | `str` | Yes | Latin, Devanagari, Tamil, Mixed_Tamil_Latin, Mixed_Devanagari_Latin | `Devanagari` |
| `timestamp` | `datetime` | No | - | `2024-03-03T05:16:24Z` |
| `reply_delay_seconds` | `float` | Yes | - | `2611.4` |
| `channel` | `str` | Yes | - | `WhatsApp` |
| `campaign_id` | `str` | Yes | - | `` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 12. `followup_labels.csv`

- **Purpose**: Reviewed fatigue, disengagement, intent, and recommended action labels linked to messages.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `label_id`
- **Foreign Keys**: `message_id` -> `conversations.message_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `label_id` | `str` | No | - | `FLB_000001` |
| `message_id` | `str` | No | - | `MSG_000001` |
| `fatigue_label` | `str` | No | low, medium, high | `low` |
| `disengagement_label` | `bool` | Yes | - | `False` |
| `intent_label` | `str` | No | product_enquiry, price_enquiry, purchase_intent, appointment, support, defer, unsubscribe, general_information | `product_enquiry` |
| `recommended_action` | `str` | No | continue, slow_down, value_only, pause, stop | `continue` |
| `reviewer` | `str` | Yes | - | `qa_lead_04` |
| `annotation_source` | `str` | Yes | - | `human_qa_reviewed` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 13. `brand_stories.csv`

- **Purpose**: MSME brand stories and approved founder/craftsmanship narratives for grounded RAG.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `story_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `story_id` | `str` | No | - | `STR_000001` |
| `tenant_id` | `str` | No | - | `TEN_030836` |
| `story_type` | `str` | No | founder_story, product_story, craftsmanship, customer_story, local_community, festival, business_milestone | `craftsmanship` |
| `story_text` | `str` | No | - | `Noida में Dakshin Noida Gadget Hub की टीम पारंपरिक क...` |
| `language` | `str` | No | English, Hindi, Tamil, Tanglish, Hinglish | `Hindi` |
| `tone` | `str` | Yes | - | `informative` |
| `approved_flag` | `bool` | Yes | - | `True` |
| `consent_reference` | `str` | Yes | - | `OWNER_APPROVED_000001` |
| `created_at` | `datetime` | Yes | - | `2025-01-31T07:51:18Z` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 14. `content_posts.csv`

- **Purpose**: MSME marketing content posts with novelty, similarity, claim check, and downstream outcomes.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `post_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `campaign_id` -> `campaigns.campaign_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `post_id` | `str` | No | - | `PST_000001` |
| `tenant_id` | `str` | No | - | `TEN_011747` |
| `campaign_id` | `str` | Yes | - | `CAM_011747` |
| `caption` | `str` | No | - | `3 things Home Decor & Corporate Gifting Buyers shoul...` |
| `content_language` | `str` | No | English, Hindi, Tamil, Tanglish, Hinglish | `English` |
| `content_angle` | `str` | Yes | - | `seasonal_care` |
| `content_pillar` | `str` | No | product, story, proof, education, offer | `education` |
| `novelty_score` | `float` | Yes | - | `80.41` |
| `similarity_score` | `float` | Yes | - | `0.1959` |
| `claim_check_status` | `str` | Yes | - | `verified` |
| `approval_status` | `str` | Yes | - | `approved` |
| `published_at` | `datetime` | Yes | - | `2025-04-16T00:00:00Z` |
| `impressions` | `int` | Yes | - | `1360` |
| `clicks` | `int` | Yes | - | `62` |
| `leads_generated` | `int` | Yes | - | `9` |
| `sales_generated` | `int` | Yes | - | `1` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 15. `content_market_reference.csv`

- **Purpose**: Synthetic market reference content corpus for anti-homogenisation novelty scoring.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `reference_id`
- **Foreign Keys**: None
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `reference_id` | `str` | No | - | `REF_000001` |
| `industry` | `str` | No | Boutique, Handicrafts, Coaching, Education, Clinic, Healthcare, D2C Food, Agriculture, Beauty, Electronics, Local Retail, Professional Services | `Boutique` |
| `content_text` | `str` | No | - | `Mumbai के Boutique व्यवसाय B2C Women & Festive Shopp...` |
| `language` | `str` | No | English, Hindi, Tamil, Tanglish, Hinglish | `Hindi` |
| `content_angle` | `str` | Yes | - | `local_community_impact` |
| `source_type` | `str` | Yes | - | `synthetic_reference` |
| `licence` | `str` | Yes | - | `CC0-Synthetic-Prototype` |
| `source_reference` | `str` | Yes | - | `growthmitra_synthetic_market_corpus_v1` |
| `embedding_version` | `str` | Yes | - | `emb_v1.0` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 16. `social_calendar.csv`

- **Purpose**: Authentic Indian national/regional festival dates and clearly labeled synthetic local MSME events.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `calendar_id`
- **Foreign Keys**: None
- **Source & Provenance**: Curated Indian 2026 calendar + synthetic local MSME events

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `calendar_id` | `str` | No | - | `CAL_000001` |
| `event_name` | `str` | No | - | `Makar Sankranti / Pongal` |
| `event_date` | `date` | No | - | `2026-01-14` |
| `event_type` | `str` | No | - | `national_regional_festival` |
| `region` | `str` | Yes | - | `South & Pan-India` |
| `state` | `str` | Yes | - | `Tamil Nadu` |
| `business_relevance` | `float` | Yes | - | `0.92` |
| `recommended_content_pillar` | `str` | Yes | product, story, proof, education, offer | `offer` |
| `language` | `str` | Yes | English, Hindi, Tamil, Tanglish, Hinglish | `Tamil` |
| `source_reference` | `str` | Yes | - | `official_indian_calendar_2026` |
| `data_source` | `str` | No | - | `curated_public_calendar` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 17. `campaigns.csv`

- **Purpose**: Marketing campaigns with objective, budget, channel, holdout rate, and lifecycle status.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `campaign_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `campaign_id` | `str` | No | - | `CAM_000001` |
| `tenant_id` | `str` | No | - | `TEN_000001` |
| `campaign_name` | `str` | No | - | `Referral Footfall - D2C Food` |
| `objective` | `str` | No | enquiries, sales, footfall, win_back, appointment | `footfall` |
| `budget` | `float` | Yes | - | `19212.91` |
| `start_date` | `date` | No | - | `2024-07-21` |
| `end_date` | `date` | No | - | `2024-07-31` |
| `channel` | `str` | Yes | WhatsApp, SMS, Email, Phone, Instagram, Web | `Instagram` |
| `target_language` | `str` | Yes | English, Hindi, Tamil, Tanglish, Hinglish | `Hindi` |
| `holdout_percentage` | `float` | Yes | - | `0.1` |
| `campaign_status` | `str` | Yes | - | `completed` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 18. `campaign_assignments.csv`

- **Purpose**: Consent-verified randomized treatment/control/ineligible assignments for causal uplift.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `assignment_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `campaign_id` -> `campaigns.campaign_id`, `lead_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `assignment_id` | `str` | No | - | `ASN_000001` |
| `tenant_id` | `str` | No | - | `TEN_021340` |
| `campaign_id` | `str` | No | - | `CAM_021340` |
| `lead_id` | `str` | No | - | `LEAD_000001` |
| `group_assignment` | `str` | No | treatment, control, ineligible | `ineligible` |
| `assignment_timestamp` | `datetime` | Yes | - | `2024-09-29T08:49:48Z` |
| `eligibility_status` | `str` | Yes | - | `ineligible_consent_not_granted` |
| `consent_check_status` | `str` | Yes | - | `blocked` |
| `randomization_seed` | `int` | Yes | - | `42` |
| `assignment_probability` | `float` | Yes | - | `0.0` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 19. `campaign_events.csv`

- **Purpose**: Causal campaign funnel events (delivered -> opened -> clicked -> purchase/offline_conversion).
- **Minimum Row Count**: 30,000 (Actual generated: **45,650**)
- **Primary Key**: `event_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `campaign_id` -> `campaigns.campaign_id`, `lead_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `event_id` | `str` | No | - | `CEV_000001` |
| `tenant_id` | `str` | No | - | `TEN_026211` |
| `campaign_id` | `str` | No | - | `CAM_026211` |
| `lead_id` | `str` | No | - | `LEAD_000003` |
| `event_type` | `str` | No | delivered, opened, clicked, replied, enquiry, purchase, offline_conversion, opted_out | `delivered` |
| `event_timestamp` | `datetime` | No | - | `2025-03-19T14:21:27Z` |
| `tracking_code` | `str` | Yes | - | `TRK_026211_000003` |
| `channel` | `str` | Yes | WhatsApp, SMS, Email, Phone, Instagram, Web | `Phone` |
| `attributed_revenue` | `float` | Yes | - | `0.0` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 20. `sales.csv`

- **Purpose**: Online and offline INR sales transactions linked to leads and campaigns with hashed payment refs.
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `sale_id`
- **Foreign Keys**: `tenant_id` -> `businesses.tenant_id`, `lead_id` -> `leads.lead_id`
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `sale_id` | `str` | No | - | `SAL_000001` |
| `tenant_id` | `str` | No | - | `TEN_002831` |
| `lead_id` | `str` | No | - | `LEAD_000007` |
| `campaign_id` | `str` | Yes | - | `` |
| `transaction_date` | `datetime` | No | - | `2024-09-18T07:48:06Z` |
| `amount` | `float` | No | - | `13053.52` |
| `payment_reference_hash` | `str` | Yes | - | `74710f39f1b6130f18c639b6cbdc43f9` |
| `coupon_code` | `str` | Yes | - | `` |
| `attribution_source` | `str` | Yes | - | `offline_cash_pos` |
| `verification_status` | `str` | Yes | - | `verified_pos_receipt` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |

## 21. `language_samples.csv`

- **Purpose**: Multilingual and code-mixed MSME language benchmark samples (English, Hindi, Tamil, Hinglish, Tanglish).
- **Minimum Row Count**: 30,000 (Actual generated: **32,000**)
- **Primary Key**: `sample_id`
- **Foreign Keys**: None
- **Source & Provenance**: Synthetic MSME prototype generator (`data_source=synthetic`)

| Column | Type | Nullable | Allowed Values / Constraints | Example Value |
|---|---|---|---|---|
| `sample_id` | `str` | No | - | `LNG_000001` |
| `text` | `str` | No | - | `Abhi ready nahi hain CCTV kit lene ko, thoda gap rak...` |
| `language` | `str` | No | English, Hindi, Tamil, Tanglish, Hinglish | `Hinglish` |
| `script` | `str` | No | Latin, Devanagari, Tamil, Mixed_Tamil_Latin, Mixed_Devanagari_Latin | `Latin` |
| `intent` | `str` | No | product_enquiry, price_enquiry, purchase_intent, appointment, support, defer, unsubscribe, general_information | `defer` |
| `sentiment` | `str` | No | positive, neutral, negative | `neutral` |
| `code_mixed_flag` | `bool` | Yes | - | `True` |
| `transliteration` | `str` | Yes | - | `romanized_hindi_english` |
| `annotation_source` | `str` | Yes | - | `curated_multilingual_synthetic` |
| `reviewer_status` | `str` | Yes | - | `reviewed_approved` |
| `split` | `str` | No | train, val, test | `train` |
| `data_source` | `str` | Yes | - | `synthetic` |
| `record_version` | `str` | Yes | - | `v1.0` |
