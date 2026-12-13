# GrowthMitra API Contract (`/api/v1`)

All endpoints are served by the FastAPI backend (`app.main:app`) under prefix `/api/v1`.

## Standard Response Envelopes

### Success
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {},
  "meta": {}
}
```

### Error
```json
{
  "success": false,
  "message": "Clear error message",
  "error": {
    "code": "VALIDATION_ERROR | UNAUTHORIZED | FORBIDDEN | NOT_FOUND | CONFLICT | INTERNAL_SERVER_ERROR",
    "details": {}
  }
}
```

## Implemented Endpoints

| Method | Route | Purpose | Auth | Request / Params | Response `data` | DB Entities | Frontend Page | Status |
|---|---|---|---|---|---|---|---|---|
| `GET` | `/api/v1/health` | Liveness check | Public | None | `{status, service, environment}` | None | Settings | Complete |
| `GET` | `/api/v1/ready` | Readiness check (DB + ML artifacts) | Public | None | `{status, database, ml}` | DB Engine | Settings | Complete |
| `POST` | `/api/v1/auth/register` | Register owner user & issue JWT | Public | `{email, fullName, password}` | `{accessToken, tokenType, user}` | `User` | Settings | Complete |
| `POST` | `/api/v1/auth/login` | Authenticate & issue Bearer JWT | Public | `{email, password}` | `{accessToken, tokenType, user}` | `User` | Settings | Complete |
| `GET` | `/api/v1/auth/me` | Current actor identity | Optional/JWT | Bearer token | `{sub, role, email}` | `User` | Settings | Complete |
| `GET` | `/api/v1/leads` | List leads with filter/search/pagination | Actor | `status, temperature, consentStatus, language, search, limit, offset` | `Lead[]` (+ `meta.total`) | `Lead` | Leads, Dashboard | Complete |
| `POST` | `/api/v1/leads` | Create lead + initial consent + ML score | Actor | `LeadCreateRequest` | `Lead` | `Lead`, `ConsentRecord`, `Interaction` | Leads | Complete |
| `GET` | `/api/v1/leads/{id}` | Fetch lead details | Actor | `lead_id` | `Lead` | `Lead` | LeadDetail | Complete |
| `PATCH` | `/api/v1/leads/{id}` | Update lead status/consent/fields | Actor | `LeadUpdateRequest` | `Lead` | `Lead`, `ConsentRecord`, `Interaction`, `AuditLog` | LeadDetail, Intelligence | Complete |
| `POST` | `/api/v1/leads/{id}/notes` | Save internal owner note | Actor | `{note}` | `{leadId, notes}` | `Lead`, `Interaction` | LeadDetail | Complete |
| `GET` | `/api/v1/leads/{id}/interactions` | List lead timeline interactions | Actor | `lead_id` | `Interaction[]` | `Interaction` | LeadDetail | Complete |
| `GET` | `/api/v1/leads/{id}/conversation` | List conversation messages | Actor | `lead_id` | `ConversationMessage[]` | `ConversationMessage` | FollowUps | Complete |
| `POST` | `/api/v1/leads/{id}/conversation` | Consent-checked message save (sandbox) | Actor | `{body, sender}` | `ConversationMessage` (or `403` if blocked) | `ConversationMessage`, `Interaction`, `AuditLog` | FollowUps | Complete |
| `POST` | `/api/v1/intelligence/leads/{id}/score` | Run LightGBM + Fit/Intent/Confidence scoring | Actor | `lead_id` | `{lead, scoringStatus, modelVersion, fitScore, intentScore, confidence, reasons}` | `Lead`, `Interaction` | Intelligence, LeadDetail | Complete |
| `GET` | `/api/v1/intelligence/leads/{id}/reasons` | Plain-language score reasons | Actor | `lead_id` | `{fit, intent, confidence, top}` | `Lead`, `Interaction` | Intelligence, LeadDetail | Complete |
| `GET` | `/api/v1/intelligence/account-graph` | Consented first-party account groups & edges | Actor | None | `{groups, edges}` | `AccountGroup`, `AccountEdge` | Intelligence, LeadDetail | Complete |
| `GET` | `/api/v1/intelligence/fairness` | Slice metrics by language, source, locality | Actor | None | `FairnessSlice[]` | `Lead` | Intelligence | Complete |
| `GET` | `/api/v1/follow-ups` | List follow-up queue | Actor | None | `FollowUp[]` | `FollowUp` | FollowUps | Complete |
| `POST` | `/api/v1/follow-ups/{id}/approve` | Approve follow-up after backend consent guard | Actor | `followup_id` | `FollowUp` (or `403` if blocked) | `FollowUp`, `Lead`, `AuditLog` | FollowUps | Complete |
| `PATCH` | `/api/v1/follow-ups/{id}/action` | Update fatigue back-off action | Actor | `{action}` | `FollowUp` | `FollowUp`, `AuditLog` | FollowUps | Complete |
| `GET` | `/api/v1/follow-ups/sequences` | List sequence templates | Actor | None | `SequenceTemplate[]` | Static config | FollowUps | Complete |
| `GET` | `/api/v1/content` | List generated content drafts | Actor | None | `GeneratedContent[]` | `GeneratedContent` | ContentStudio | Complete |
| `POST` | `/api/v1/content/generate` | Brand-grounded generation + ML novelty + claim check | Actor | `ContentGenerateRequest` | `GeneratedContent[]` (3 angles) | `Business`, `Product`, `BrandStory`, `GeneratedContent` | ContentStudio | Complete |
| `PATCH` | `/api/v1/content/{id}` | Edit/approve content draft + recompute novelty | Actor | `ContentUpdateRequest` | `GeneratedContent` | `GeneratedContent` | ContentStudio | Complete |
| `GET` | `/api/v1/planner/posts` | List scheduled & draft social posts | Actor | None | `PlannerPost[]` | `PlannerPost` | Planner | Complete |
| `POST` | `/api/v1/planner/posts` | Add planned post | Actor | `PlannerPostCreateRequest` | `PlannerPost` | `PlannerPost` | Planner | Complete |
| `PATCH` | `/api/v1/planner/posts/{id}` | Move date, change pillar, approve, mark published | Actor | `PlannerPostUpdateRequest` | `PlannerPost` | `PlannerPost` | Planner | Complete |
| `GET` | `/api/v1/campaigns` | List campaigns | Actor | None | `Campaign[]` | `Campaign` | Campaigns | Complete |
| `POST` | `/api/v1/campaigns` | Create campaign with backend consent counts & holdout | Actor | `CampaignCreateRequest` | `Campaign` | `Campaign`, `Lead`, `AuditLog` | Campaigns | Complete |
| `GET` | `/api/v1/campaigns/{id}` | Get campaign detail | Actor | `campaign_id` | `Campaign` | `Campaign` | CampaignDetail | Complete |
| `PATCH` | `/api/v1/campaigns/{id}` | Update campaign status/spend | Actor | `CampaignUpdateRequest` | `Campaign` | `Campaign` | CampaignDetail | Complete |
| `GET` | `/api/v1/analytics/dashboard` | Today KPIs, funnel, trends, consent health | Actor | None | `{kpis, funnel, leadTrend, revenueTrend}` | `Lead`, `Campaign`, `ConsentRecord`, `FollowUp`, `Sale` | Dashboard | Complete |
| `GET` | `/api/v1/analytics/overview` | Time-windowed analytics, sales, content & compliance | Actor | `?days=7\|30\|90` | `{kpis, funnel, sales, contentSummary, complianceSummary}` | `Lead`, `Sale`, `Campaign`, `PlannerPost`, `ConsentRecord` | Analytics | Complete |
| `GET` | `/api/v1/analytics/sales` | List recorded sales | Actor | None | `Sale[]` | `Sale` | Analytics | Complete |
| `POST` | `/api/v1/analytics/sales` | Record attributed online/offline sale | Actor | `SaleCreateRequest` | `Sale` | `Sale`, `Lead` | Analytics | Complete |
| `GET` | `/api/v1/catalogue/products` | List catalogue products | Actor | None | `Product[]` | `Product` | Catalogue | Complete |
| `POST` | `/api/v1/catalogue/products` | Add product | Actor | `ProductCreateRequest` | `Product` | `Product` | Catalogue | Complete |
| `PATCH` | `/api/v1/catalogue/products/{id}` | Edit product / active toggle | Actor | `ProductUpdateRequest` | `Product` | `Product` | Catalogue | Complete |
| `GET` | `/api/v1/brand` | Get business profile, stories & glossary | Actor | None | `{business, stories, extra}` | `Business`, `BrandStory` | BrandProfile | Complete |
| `PATCH` | `/api/v1/brand` | Update brand profile & glossary | Actor | `BrandUpdateRequest` | `{business, extra}` | `Business` | BrandProfile, Copilot | Complete |
| `POST` | `/api/v1/brand/stories` | Add approved brand story | Actor | `BrandStoryCreateRequest` | `BrandStory` | `BrandStory` | BrandProfile | Complete |
| `GET` | `/api/v1/compliance/consents` | List consent ledger | Actor | None | `ConsentRecord[]` | `ConsentRecord` | Compliance | Complete |
| `PATCH` | `/api/v1/compliance/consents/{id}` | Update/withdraw consent & sync lead + audit | Actor | `{status}` | `ConsentRecord` | `ConsentRecord`, `Lead`, `AuditLog` | Compliance | Complete |
| `POST` | `/api/v1/compliance/preflight` | Run deterministic communication pre-flight check | Actor | `PreflightRequest` | `{consent, frequencyCap, quietHours, suppression, decision}` | `AuditLog` | Compliance, FollowUps | Complete |
| `GET` | `/api/v1/compliance/audit-log` | List compliance & decision audit trail | Actor | None | `AuditLog[]` | `AuditLog` | Compliance | Complete |
| `GET` | `/api/v1/copilot/plan` | Dynamic 5-step MSME growth plan from DB counts | Actor | None | `{businessName, location, catalogueCount, steps}` | `Business`, `Lead`, `ConsentRecord`, `Product` | Copilot | Complete |
| `GET` | `/api/v1/settings` | Workspace settings & integration status (no secrets) | Actor | None | `{business, settings, integrations}` | `Business` | Settings | Complete |
| `PATCH` | `/api/v1/settings` | Update quiet hours, caps, notifications, profile | Actor | `SettingsUpdateRequest` | `{business, settings}` | `Business` | Settings | Complete |
