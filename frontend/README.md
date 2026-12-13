# GrowthMitra Frontend

React + TypeScript + Vite single-page application for **GrowthMitra** — an integrated, consent-first, vernacular-ready MSME growth workspace connected to the Python FastAPI backend (`/api/v1`).

> Related documentation: [Root Project README](../README.md) | [Backend Documentation](../backend/README.md) | [API Contract](../docs/API_CONTRACT.md)

---

## Table of Contents

1. [Frontend Overview](#1-frontend-overview)
2. [Technology Stack](#2-technology-stack)
3. [Frontend Folder Structure](#3-frontend-folder-structure)
4. [Application Routes and Navigation](#4-application-routes-and-navigation)
5. [Page-by-Page Documentation](#5-page-by-page-documentation)
6. [Frontend API Integration](#6-frontend-api-integration)
7. [Frontend Data Models](#7-frontend-data-models)
8. [User Interface and Design System](#8-user-interface-and-design-system)
9. [State Management and Data Fetching](#9-state-management-and-data-fetching)
10. [Environment Variables](#10-environment-variables)
11. [Frontend Installation](#11-frontend-installation)
12. [Frontend and Backend Connection](#12-frontend-and-backend-connection)
13. [Testing and Troubleshooting](#13-testing-and-troubleshooting)
14. [Deployment](#14-deployment)
15. [Frontend Implementation Status](#15-frontend-implementation-status)

---

## 1. Frontend Overview

The GrowthMitra frontend delivers a unified SaaS workspace designed for Indian MSME owners and staff (boutiques, handicraft sellers, coaching centres, clinics, D2C food brands, and local retailers). Rather than duplicating business logic in the browser, all scoring, consent pre-flight blocks, campaign audience checks, and analytics aggregations live in the Python FastAPI backend.

Key architectural characteristics:
- **Unified Entity Model**: All 15 pages share TypeScript definitions in `src/types/index.ts` covering businesses, leads, interactions, consents, follow-ups, products, content drafts, planner posts, campaigns, and offline/online sales.
- **Strict Live vs. Demo Separation**: When `VITE_API_BASE_URL` is configured (`DATA_MODE === 'live'`), every query and mutation targets the FastAPI `/api/v1` endpoints directly and never falls back silently to demo fixtures on error. Leaving `VITE_API_BASE_URL` empty enables clearly labeled `Demo Mode` using `src/data/demoData.ts`.
- **Multilingual UI Shell**: Supports live interface label switching across English (`en`), Tamil (`ta`), and Hindi (`hi`) via `AppContext` and `src/lib/i18n.ts`, while business lead/content records support `English`, `Tamil`, `Hindi`, `Tanglish`, and `Hinglish`.

---

## 2. Technology Stack

Derived directly from [`package.json`](package.json):

| Layer | Package | Version (`package.json`) | Usage in App |
|---|---|---|---|
| **Core Framework** | `react`, `react-dom` | `^18.3.1` | Component rendering & SPA DOM mount |
| **Language** | `typescript` | `^5.5.3` | Strict static typing across pages, services & types |
| **Build Tool** | `vite`, `@vitejs/plugin-react` | `^5.4.8`, `^4.3.1` | Dev server, HMR, Rollup production bundling |
| **Styling & Design** | `tailwindcss`, `tailwindcss-animate`, `class-variance-authority`, `clsx`, `tailwind-merge` | `^3.4.13`, `^1.0.7`, `^0.7.0`, `^2.1.1`, `^2.5.2` | Utility-first light forest-green design tokens |
| **UI Primitives** | `@radix-ui/react-*` (accordion, dialog, dropdown-menu, select, tabs, toast, tooltip, etc.), `cmdk`, `vaul`, `sonner`, `input-otp` | Radix `1.x`–`2.x` | Accessible shadcn/ui components under `src/components/ui/` |
| **Routing** | `react-router-dom` | `^7.18.7` | Client-side navigation & parameterized routes (`:leadId`, `:campaignId`) |
| **Server State** | `@tanstack/react-query` | `^5.108.7` | Query caching (`staleTime: 30_000`), mutations & invalidation |
| **Charts** | `recharts` | `^2.12.7` | Responsive line, bar, and funnel charts |
| **Icons** | `lucide-react` | `^0.446.0` | Consistent vector iconography |
| **Forms & Validation** | `react-hook-form`, `zod`, `@hookform/resolvers`, `date-fns`, `react-day-picker` | `^7.53.0`, `^3.23.8`, `^3.9.0`, `^3.6.0`, `^8.10.1` | Form UI primitives & date utilities |
| **Linting & Types** | `eslint`, `typescript-eslint`, `eslint-plugin-react-hooks`, `eslint-plugin-react-refresh` | `^9.11.1`, `^8.7.0` | Static code & TypeScript verification |
| **Unused Starter Package** | `@supabase/supabase-js` | `^2.58.0` | Present in starter dependencies only; **unused** (backend uses FastAPI REST) |

---

## 3. Frontend Folder Structure

```text
frontend/
├── .env.example                     # VITE_API_BASE_URL template
├── .gitignore                       # Ignores node_modules/, dist/, *.tsbuildinfo, .env* (except examples)
├── components.json                  # shadcn/ui CLI configuration
├── eslint.config.js                 # ESLint v9 flat config for TS/React
├── index.html                       # Root HTML mount + page metadata
├── package.json                     # Dependencies & npm scripts
├── package-lock.json                # Locked dependency tree
├── postcss.config.js                # PostCSS + Tailwind pipeline
├── tailwind.config.js               # Theme colors, Inter font, border radius, animations
├── tsconfig.json / tsconfig.app.json / tsconfig.node.json
├── vite.config.ts                   # Vite build config & `@/` path alias -> `./src`
└── src/
    ├── main.tsx                     # QueryClientProvider, AppProvider, BrowserRouter, Toaster
    ├── App.tsx                      # Central React Router route definitions
    ├── index.css                    # CSS HSL design tokens & accessibility focus styles
    ├── App.css
    ├── vite-env.d.ts
    ├── components/
    │   ├── layout/
    │   │   ├── AppLayout.tsx        # Responsive shell (Sidebar + Topbar + Outlet + MobileNav)
    │   │   ├── Sidebar.tsx          # Collapsible desktop sidebar + fixed mobile bottom nav
    │   │   └── Topbar.tsx           # Global search, Live/Demo mode badge, EN/TA/HI selector, alerts
    │   ├── shared/
    │   │   ├── PageParts.tsx        # PageHeader, StatCard, SectionCard, ApiErrorAlert (with Retry)
    │   │   └── StatusBadge.tsx      # Semantic status/consent/temperature pills + ScoreBar
    │   └── ui/                      # 48 shadcn/ui Radix components (button, dialog, table, tabs, etc.)
    ├── context/
    │   └── AppContext.tsx           # Interface language state (`en` | `ta` | `hi`) & translator `t()`
    ├── data/
    │   └── demoData.ts              # Clearly isolated offline Demo Mode fixtures
    ├── hooks/
    │   ├── useApi.ts                # All TanStack Query `useQuery` and `useMutation` hooks + `qk` keys
    │   └── use-toast.ts             # Toast notification hook
    ├── lib/
    │   ├── format.ts                # INR currency formatting (`formatINR`), timestamps, `initials`
    │   ├── i18n.ts                  # EN / TA / HI navigation translations
    │   └── utils.ts                 # `cn()` class merger
    ├── pages/                       # 15 workspace route pages + NotFound.tsx
    ├── services/
    │   ├── apiClient.ts             # `apiFetch()`, `ApiError`, Bearer JWT storage, timeout, `DATA_MODE`
    │   └── index.ts                 # Dual-mode domain services (`authService` ... `copilotService`)
    └── types/
        └── index.ts                 # Shared TypeScript interfaces matching backend JSON responses
```

---

## 4. Application Routes and Navigation

Defined in [`src/App.tsx`](src/App.tsx) and rendered inside `<AppLayout />`:

| Route | Page Component | Sidebar Group | Purpose | Access / Protection |
|---|---|---|---|---|
| `/` | Redirect (`Navigate`) | — | Redirects to `/dashboard` | Public SPA route |
| `/dashboard` | `Dashboard` | Overview | Daily KPIs, next best actions, funnel, trends & consent summary | Actor / Optional JWT |
| `/leads` | `Leads` | Growth Workspace | Lead directory, multi-filter search, Add Lead modal, CSV preview | Actor / Optional JWT |
| `/leads/:leadId` | `LeadDetail` | Growth Workspace | Dynamic lead profile, Fit/Intent/Confidence modal, notes & consent edits | Actor / Optional JWT |
| `/intelligence` | `Intelligence` | Growth Workspace | Fit/Intent/Confidence inspection, score recomputation, account graph & fairness | Actor / Optional JWT |
| `/follow-ups` | `FollowUps` | Growth Workspace | Inbox, chat preview, fatigue back-off governor, approval & sequence templates | Actor / Optional JWT |
| `/content` | `ContentStudio` | Growth Workspace | Brand-grounded 3-angle generation, novelty score & claim review | Actor / Optional JWT |
| `/planner` | `Planner` | Growth Workspace | Month/Week/List social content calendar & status tracking | Actor / Optional JWT |
| `/campaigns` | `Campaigns` | Growth Workspace | 3-step holdout campaign wizard & audience eligibility breakdown | Actor / Optional JWT |
| `/campaigns/:campaignId` | `CampaignDetail` | Growth Workspace | Single-campaign holdout conversions, lift CI & status/spend updates | Actor / Optional JWT |
| `/analytics` | `Analytics` | Growth Workspace | 7d/30d/90d funnel, offline vs. attributed sales & uplift summary | Actor / Optional JWT |
| `/catalogue` | `Catalogue` | Business | Product pricing, stock, margins & approved/prohibited claim rules | Actor / Optional JWT |
| `/brand` | `BrandProfile` | Business | Business tone, audience glossary, regional expressions & brand stories | Actor / Optional JWT |
| `/compliance` | `Compliance` | Business | Consent ledger, revocation/grant controls, pre-flight checker & audit logs | Actor / Optional JWT |
| `/copilot` | `Copilot` | Assistant | Dynamic 5-step MSME readiness plan driven by backend entity counts | Actor / Optional JWT |
| `/settings` | `Settings` | System | Quiet hours, frequency caps, notifications, JWT auth login & readiness status | Actor / Optional JWT |
| `*` | `NotFound` | — | Fallback 404 screen displaying unmatched pathname | Public |

---

## 5. Page-by-Page Documentation

Every page fetches via `useApi.ts`, shows loading `Skeleton` states, displays `ApiErrorAlert` with Retry on live errors, and triggers cache invalidation on mutations.

| Page | Key Components & Interactions | Data Displayed | Backend Endpoints Used | Status |
|---|---|---|---|---|
| **Dashboard** (`Dashboard.tsx`) | `StatCard`, `SectionCard`, `ResponsiveContainer` (Recharts `LineChart`), `ApiErrorAlert` | 6 KPI cards, 3 Next Best Actions, horizontal funnel, lead/revenue trends, consent health | `GET /analytics/dashboard`, `GET /leads`, `GET /follow-ups`, `GET /campaigns` | Complete |
| **Leads** (`Leads.tsx`) | Search/filter controls, responsive table/cards, pagination, `AddLeadDialog`, `CsvImportDialog` (demo client parser) | Filtered lead list, Fit/Intent/Confidence badges, consent & status tags | `GET /leads`, `POST /leads` | Complete (CSV import UI runs local demo preview) |
| **LeadDetail** (`LeadDetail.tsx`) | Profile header, `ScoreBar`, Edit modal, Note modal, Score Breakdown modal, status/consent buttons | Full lead details, timeline interactions, related account group edges | `GET /leads/{id}`, `PATCH /leads/{id}`, `POST /leads/{id}/notes`, `GET /leads/{id}/interactions`, `POST /intelligence/leads/{id}/score`, `GET /intelligence/leads/{id}/reasons`, `GET /intelligence/account-graph` | Complete |
| **Intelligence** (`Intelligence.tsx`) | Tier summary cards, filterable scoring table, Fit/Intent/Confidence detail drawer, lightweight account graph viewer, fairness slice table | Separated Fit/Intent/Confidence scores, top 3 reason codes, `scoringStatus`, consented graph nodes/edges, slice metrics | `GET /leads`, `POST /intelligence/leads/{id}/score`, `GET /intelligence/leads/{id}/reasons`, `PATCH /leads/{id}`, `GET /intelligence/account-graph`, `GET /intelligence/fairness` | Complete |
| **FollowUps** (`FollowUps.tsx`) | Queue summary cards, Inbox list, Chat Conversation panel, Fatigue `Progress` governor, Back-off action buttons, Hard Rules card, Sequence Designer | Conversation messages, suggested reply, fatigue score (`0-100`), pre-flight decision; displays error toast when `HTTP 403` blocks send | `GET /follow-ups`, `POST /follow-ups/{id}/approve`, `PATCH /follow-ups/{id}/action`, `GET /follow-ups/sequences`, `GET /leads/{id}`, `GET /leads/{id}/conversation`, `POST /leads/{id}/conversation`, `POST /compliance/preflight` | Complete (API + DB sandbox; no live WhatsApp webhook) |
| **ContentStudio** (`ContentStudio.tsx`) | Brief generation form, Brand-grounding indicator, 3 directional cards (`story`, `offer`, `educational`), inline edit/approve | Headline, caption, CTA, language, novelty %, similarity %, claim checks & AI disclosure | `GET /content`, `POST /content/generate`, `PATCH /content/{id}`, `GET /catalogue/products` | Complete (deterministic grounded generation unless external LLM configured) |
| **Planner** (`Planner.tsx`) | View switcher (`month` / `week` / `list`), `AddPostDialog`, date/pillar edit controls, caption preview dialog, pillar balance panel | Scheduled posts, platforms, pillars, verified vs. synthetic festival flag, draft/approved/published state | `GET /planner/posts`, `POST /planner/posts`, `PATCH /planner/posts/{id}` | Complete (manual publishing tracking; no auto-post API) |
| **Campaigns** (`Campaigns.tsx`) | Summary KPIs, 3-step creation wizard, Consent audience filter preview, campaign table linking to `/campaigns/:campaignId` | Total audience vs. eligible/blocked/missing consent, holdout %, treatment/holdout conversions, lift estimates | `GET /campaigns`, `POST /campaigns`, `GET /leads`, `GET /compliance/consents`, `GET /catalogue/products` | Complete |
| **CampaignDetail** (`CampaignDetail.tsx`) | Holdout summary cards, variant performance preview, status & spend editor | Single-campaign holdout conversions, attributed/offline counts, `liftEstimatePct` & `liftCI` | `GET /campaigns/{id}`, `PATCH /campaigns/{id}` | Complete |
| **Analytics** (`Analytics.tsx`) | Window selector (`7`/`30`/`90` days), KPI cards, Recharts `BarChart`, Record Sale modal, offline attribution summary | Observed vs. attributed vs. offline sales, uplift CI ranges, content & compliance KPIs | `GET /analytics/overview?days=...`, `GET /campaigns`, `GET /leads`, `POST /analytics/sales` | Complete |
| **Catalogue** (`Catalogue.tsx`) | Category filter, search bar, Add/Edit Product modal, active toggle | INR prices, stock, discount cap %, margin floor %, approved vs. prohibited claims | `GET /catalogue/products`, `POST /catalogue/products`, `PATCH /catalogue/products/{id}` | Complete |
| **BrandProfile** (`BrandProfile.tsx`) | Business identity form, glossary tag inputs (words to use/avoid, local expressions, honorifics), Add Brand Story modal | Business profile, brand glossary, catalogue link count, approved brand stories | `GET /brand`, `PATCH /brand`, `POST /brand/stories`, `GET /catalogue/products` | Complete |
| **Compliance** (`Compliance.tsx`) | Consent ledger table with grant/withdraw toggles, Interactive Pre-Flight Check simulator, Audit Log viewer | Consent status/method/evidence ref, real-time pre-flight rules, immutable backend audit logs | `GET /compliance/consents`, `PATCH /compliance/consents/{id}`, `POST /compliance/preflight`, `GET /compliance/audit-log` | Complete |
| **Copilot** (`Copilot.tsx`) | Dynamic onboarding checklist cards with deep links to target workspace pages | Business name, location, active product count, 5 dynamic completion steps | `GET /copilot/plan`, `GET /brand`, `GET /catalogue/products` | Complete |
| **Settings** (`Settings.tsx`) | Backend `/health` & `/ready` badge display, JWT login/register/logout form, compliance & notification form | Environment mode, DB/ML status, quiet hours, weekly frequency cap, team member list | `GET /settings`, `PATCH /settings`, `POST /auth/login`, `POST /auth/register`, `GET /health`, `GET /ready` | Complete |

---

## 6. Frontend API Integration

Implemented across [`src/services/apiClient.ts`](src/services/apiClient.ts), [`src/services/index.ts`](src/services/index.ts), and [`src/hooks/useApi.ts`](src/hooks/useApi.ts):

- **Base URL & Dual Mode**: Reads `import.meta.env.VITE_API_BASE_URL` (e.g., `http://localhost:8000/api/v1`). Sets `DATA_MODE = API_BASE_URL ? 'live' : 'demo'`.
- **Central `apiFetch<T>`**:
  - Enforces a `12,000ms` timeout via `AbortController`.
  - Attaches `Content-Type: application/json` and `Authorization: Bearer <token>` if `localStorage['gm_access_token']` exists.
  - Unwraps `{ success, data, meta }` envelopes on HTTP `2xx` responses.
  - Throws `ApiError(message, status, code, details)` on HTTP `4xx/5xx`, timeouts (`408`), or network errors (`0`), **without** silently falling back to demo data.
- **Exported Service Modules (`src/services/index.ts`)**: `authService`, `leadService`, `intelligenceService`, `interactionService`, `consentService`, `preflightService`, `followUpService`, `contentService`, `plannerService`, `campaignService`, `productService`, `brandService`, `settingsService`, `analyticsService`, `salesService`, `accountGraphService`, `fairnessService`, `auditService`, and `copilotService`.

---

## 7. Frontend Data Models

[`src/types/index.ts`](src/types/index.ts) defines canonical TypeScript interfaces shared across all modules and aligned 1:1 with backend Pydantic serializers (`app/services/serializers.py`):
- `Business`, `Lead` (with distinct `fitScore`, `intentScore`, `confidence`, `score`, `temperature`, `status`, `consentStatus`), `LeadScoreReason`
- `AccountNode`, `AccountEdge`, `AccountGroup`, `Interaction`
- `ConsentRecord`, `FollowUp`, `ConversationMessage`, `SequenceTemplate`
- `BrandStory`, `Product`, `GeneratedContent`, `PlannerPost`
- `Campaign`, `CampaignAssignment`, `Sale`, `KpiCardData`, `ActionRecommendation`, `FairnessSlice`

Type synchronization between frontend and backend is maintained manually via [docs/API_CONTRACT.md](../docs/API_CONTRACT.md) (`Not implemented`: automated OpenAPI-to-TS codegen).

---

## 8. User Interface and Design System

Defined in [`src/index.css`](src/index.css) and [`tailwind.config.js`](tailwind.config.js):
- **Theme & Palette (HSL tokens in `:root`)**:
  - Background: `150 13% 97%` (warm light off-white)
  - Card Surface: `0 0% 100%` with crisp borders (`150 13% 90%`)
  - Primary Deep Forest Green: `158 64% 25%` (`#176B50` equivalent)
  - Accent Soft Green: `148 40% 92%`
  - Semantic Tokens: `--success` (`158 58% 33%`), `--warning` (`38 63% 49%`), `--danger` / `--destructive` (`0 45% 55%`), `--info` (`208 40% 47%`)
- **Typography**: `Inter`, `ui-sans-serif`, `system-ui`, `sans-serif` with `cv11`/`ss01` font features and tight heading hierarchy.
- **Layout & Accessibility**:
  - Sticky collapsible desktop `<Sidebar />` + `<Topbar />` + responsive `<MobileNav />` bottom navigation (`md:hidden`).
  - Status indicators pair semantic color with explicit text labels (`StatusBadge`).
  - Visible 2px `:focus-visible` keyboard focus rings and `@media (prefers-reduced-motion: reduce)` support.

---

## 9. State Management and Data Fetching

- **Server State (`@tanstack/react-query`)**: Initialized in [`src/main.tsx`](src/main.tsx) with `staleTime: 30_000`, `retry: 1`, and `refetchOnWindowFocus: false`. Query keys are centralized in `qk` (`src/hooks/useApi.ts`), and every `useMutation` explicitly invalidates dependent query keys (e.g., updating consent invalidates `consents`, `leads`, `auditLog`, and `dashboard`).
- **Global UI State (`AppContext`)**: Stores active UI language (`en` | `ta` | `hi`).
- **Local Component State**: Dialog toggles, pagination, active filters, and form drafts stay scoped inside their respective page components.

---

## 10. Environment Variables

Defined in [`.env.example`](.env.example):

| Variable | Required | Default / Example | Purpose |
|---|---|---|---|
| `VITE_API_BASE_URL` | Optional (`Live` vs `Demo`) | `http://localhost:8000/api/v1` | FastAPI backend `/api/v1` base URL. Leave unset/empty to activate Demo Mode fixtures. |

Never place backend `SECRET_KEY`, database passwords, or external API tokens inside Vite `VITE_*` variables.

---

## 11. Frontend Installation

Windows PowerShell commands:

```powershell
# Prerequisite: Node.js 18+ and npm
Set-Location d:\GrowthMitra\frontend
Copy-Item .env.example .env -Force
npm install
```

### Available `package.json` Scripts
- `npm run dev` — Start Vite development server (default `http://localhost:5173`)
- `npm run typecheck` — Run `tsc --noEmit -p tsconfig.app.json`
- `npm run lint` — Run `eslint .`
- `npm run build` — Run `tsc -b && vite build` (outputs to `dist/`)
- `npm run preview` — Preview production bundle locally

---

## 12. Frontend and Backend Connection

```mermaid
sequenceDiagram
    participant UI as React Page / Hook
    participant Svc as services/index.ts
    participant Client as apiClient.ts
    participant API as FastAPI (/api/v1)

    UI->>Svc: useLeads() / mutation
    alt VITE_API_BASE_URL is empty
        Svc-->>UI: Demo Mode fixture from demoData.ts
    else VITE_API_BASE_URL is set
        Svc->>Client: apiFetch(path, Bearer JWT)
        Client->>API: HTTP Request (12s timeout)
        alt 2xx {success: true, data}
            API-->>Client: JSON Envelope
            Client-->>UI: Typed data + TanStack Query cache update
        else 4xx / 5xx / Network Error
            API-->>Client: HTTP 401/403/422/500 Envelope
            Client-->>UI: Throw ApiError -> Render ApiErrorAlert + Retry (No demo fallback)
        end
    end
```

Ensure `CORS_ORIGINS` in `backend/.env` matches the frontend origin (e.g., `http://localhost:5173`).

---

## 13. Testing and Troubleshooting

- **Verified Checks**:
  - ESLint check: `npm run lint`
  - TypeScript verification: `npm run typecheck`
  - Production bundle check: `npm run build`
  - Unit / component test runner (Vitest / Jest): `Not implemented` in `package.json`.
- **Troubleshooting**:
  - *Banner says "Demo Mode — sample data"* while backend is running -> Ensure `frontend/.env` defines `VITE_API_BASE_URL=http://localhost:8000/api/v1` and restart `npm run dev` so Vite reloads environment variables.
  - *CORS blocked in DevTools* -> Verify `CORS_ORIGINS` in `backend/.env` includes exact protocol, host, and port.
  - *401 Unauthorized banner* -> Sign in via `/settings` (`POST /api/v1/auth/login`) to store a Bearer JWT.

---

## 14. Deployment

1. Configure `VITE_API_BASE_URL` in your hosting environment to point to your deployed HTTPS FastAPI `/api/v1` URL.
2. Run `npm run build` to produce static assets inside `frontend/dist/`.
3. Serve `dist/` with SPA fallback (`/* -> /index.html`) so deep links like `/leads/lead-1` and `/campaigns/camp-1` resolve on hard browser refresh.

---

## 15. Frontend Implementation Status

| Area | Status | Notes |
|---|---|---|
| Navigation, Layout & All 15 Workspace Pages | **Complete** | Connected end to end via `src/services/index.ts` and `src/hooks/useApi.ts` |
| Live API / Demo Mode Switch | **Complete** | `Topbar` badge + strict `apiClient.ts` error propagation |
| ESLint, TypeScript & Vite Production Build | **Complete** | Verified clean build (`dist/`) and `0` ESLint errors |
| CSV Bulk Import Parsing | **Demo-only** | `CsvImportDialog` in `Leads.tsx` performs client-side preview only |
| Automated Frontend Component Unit Tests | **Not implemented** | No Vitest/Testing Library suite configured in `package.json` |
