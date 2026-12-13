# GrowthMitra Frontend–Backend Integration Status

| Module | Frontend | Backend | API Connection | Database | Tests |
|---|---|---|---|---|---|
| Leads | Complete | Complete | Complete (`/api/v1/leads*`) | Complete (`leads`, `interactions`, `consent_records`) | Complete (`test_api_integration.py`) |
| Intelligence | Complete | Complete | Complete (`/api/v1/intelligence/*`) | Complete (`leads`, `account_groups`, `account_edges`) | Complete (`test_api_integration.py`) |
| Follow-ups | Complete | Complete | Complete (`/api/v1/follow-ups*`, `/leads/{id}/conversation`) | Complete (`follow_ups`, `conversation_messages`, `audit_logs`) | Complete (`test_api_integration.py`) |
| Content | Complete | Complete | Complete (`/api/v1/content*`) | Complete (`generated_contents`, `brand_stories`, `products`) | Complete (`test_api_integration.py`) |
| Planner | Complete | Complete | Complete (`/api/v1/planner/posts*`) | Complete (`planner_posts`) | Complete (`test_api_integration.py`) |
| Campaigns | Complete | Complete | Complete (`/api/v1/campaigns*`) | Complete (`campaigns`, `audit_logs`) | Complete (`test_api_integration.py`) |
| Analytics | Complete | Complete | Complete (`/api/v1/analytics/*`) | Complete (`leads`, `campaigns`, `sales`, `consent_records`) | Complete (`test_api_integration.py`) |
| Catalogue | Complete | Complete | Complete (`/api/v1/catalogue/products*`) | Complete (`products`) | Complete (`test_api_integration.py`) |
| Brand | Complete | Complete | Complete (`/api/v1/brand*`) | Complete (`businesses`, `brand_stories`) | Complete (`test_api_integration.py`) |
| Compliance | Complete | Complete | Complete (`/api/v1/compliance/*`) | Complete (`consent_records`, `audit_logs`) | Complete (`test_api_integration.py`) |
| Copilot | Complete | Complete | Complete (`/api/v1/copilot/plan`) | Complete (`businesses`, `leads`, `products`, `consent_records`) | Complete (`test_api_integration.py`) |
| Settings | Complete | Complete | Complete (`/api/v1/settings`, `/api/v1/auth/*`) | Complete (`businesses`, `users`) | Complete (`test_api_integration.py`) |

## External Provider Integration Boundaries

- **WhatsApp Delivery**: Sandbox simulation in DB (`WHATSAPP_PROVIDER=none` until live Meta/BSP credentials are configured).
- **Social Auto-Publishing**: Manual ready-to-post workflow in Planner (no live Meta Graph API posting tokens configured).
- **External LLM**: Grounded template + deterministic catalogue claim verifier + SVD novelty engine active (`LLM_PROVIDER=template_grounded` unless `LLM_API_KEY` is provided).
- **Neo4j Graph DB**: SQL/NetworkX account-graph active; optional live Neo4j Bolt sync when `NEO4J_URI` & `NEO4J_PASSWORD` are configured.
