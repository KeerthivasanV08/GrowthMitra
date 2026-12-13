import { apiFetch, authTokenStorage, demoDelay, DATA_MODE } from './apiClient';
import {
  demoBusiness, demoLeads, demoInteractions, demoConsentRecords, demoFollowUps, demoConversations,
  demoSequences, demoProducts, demoBrandStories, demoGeneratedContent, demoPlannerPosts, demoCampaigns,
  demoSales, demoScoreReasons, demoAccountEdges, demoAccountGroups, demoFairness, demoAuditLog,
  demoLeadTrend, demoRevenueTrend,
} from '@/data/demoData';
import type {
  AccountEdge, AccountGroup, BrandStory, Business, Campaign, ConsentRecord, ConversationMessage,
  FairnessSlice, FollowUp, GeneratedContent, Interaction, Lead, PlannerPost, Product, Sale,
  SequenceTemplate, Language, ConsentChannel,
} from '@/types';

const state = {
  business: { ...demoBusiness } as Business,
  brandStories: [...demoBrandStories] as BrandStory[],
  brandProfileExtra: {
    tone: 'Warm, artisan-proud, honest and respectful',
    targetAudience: 'South Indian wedding planners, boutique owners, corporate gifting buyers & families',
    wordsToUse: ['hand-crafted', 'Madurai workshop', 'artisan-made', 'custom engraving', 'transparent billing'],
    wordsToAvoid: ['cheap', 'guaranteed 100% cure', 'antique certified', 'lowest price in India'],
    localExpressions: ['Vanakkam', 'Nandri', 'Ungalukku pudicha maadhiri', 'Kalyana gift hampers'],
    honorifics: ['Sir / Madam', 'Ji', 'Avargal'],
  },
  settings: {
    quietHoursStart: '21:00',
    quietHoursEnd: '08:00',
    weeklyFrequencyCap: 3,
    requireOwnerApprovalFirstTime: true,
    notifyNewEnquiry: true,
    notifyConsentWithdrawal: true,
    notifyWeeklySummary: true,
    teamMembers: [
      { id: 'tm-1', name: 'Lakshmi Sundaram', role: 'Owner & Admin', email: 'lakshmi@ananyahandicrafts.example', active: true },
      { id: 'tm-2', name: 'Senthil Murugan', role: 'Sales & Follow-ups', email: 'senthil@ananyahandicrafts.example', active: true },
      { id: 'tm-3', name: 'Kavya Ramesh', role: 'Content & Social', email: 'kavya@ananyahandicrafts.example', active: true },
    ],
  },
  leads: [...demoLeads],
  interactions: [...demoInteractions],
  consents: [...demoConsentRecords],
  followUps: [...demoFollowUps],
  conversations: [...demoConversations],
  products: [...demoProducts],
  content: [...demoGeneratedContent],
  posts: [...demoPlannerPosts],
  campaigns: [...demoCampaigns],
  sales: [...demoSales],
  auditLog: [...demoAuditLog],
};

const clone = <T,>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
const isLive = () => DATA_MODE === 'live';

export interface LeadFilters {
  status?: string;
  search?: string;
  temperature?: string;
  consentStatus?: string;
  language?: string;
}

export interface ScoreReasonsPayload {
  fit: string[];
  intent: string[];
  confidence: string[];
  top: { code: string; explanation: string }[];
}

export interface PreflightResult {
  consent: { status: string; allowed: boolean; reason: string };
  frequencyCap: { allowed: boolean; reason: string };
  quietHours: { allowed: boolean; reason: string };
  suppression: { allowed: boolean; reason: string };
  decision: 'Allowed' | 'Blocked' | 'Requires owner review';
}

export interface ContentGenerateInput {
  objective: string;
  productId: string;
  audience: string;
  platform: string;
  language: Language;
  tone: string;
  format: string;
  offerText?: string;
  instructions?: string;
}

export const authService = {
  async login(email: string, password: string) {
    if (isLive()) {
      const res = await apiFetch<{ accessToken: string; user: { id: string; email: string; fullName: string; role: string } }>(
        '/auth/login',
        { method: 'POST', body: JSON.stringify({ email, password }) }
      );
      authTokenStorage.set(res.accessToken);
      return res;
    }
    await demoDelay();
    return { accessToken: 'demo-session', user: { id: 'user-1', email, fullName: demoBusiness.ownerName, role: 'owner' } };
  },
  async register(email: string, fullName: string, password: string) {
    if (isLive()) {
      const res = await apiFetch<{ accessToken: string; user: { id: string; email: string; fullName: string; role: string } }>(
        '/auth/register',
        { method: 'POST', body: JSON.stringify({ email, fullName, password }) }
      );
      authTokenStorage.set(res.accessToken);
      return res;
    }
    await demoDelay();
    return { accessToken: 'demo-session', user: { id: 'user-1', email, fullName, role: 'owner' } };
  },
  logout() {
    authTokenStorage.clear();
  },
};

export const leadService = {
  async list(filters?: LeadFilters): Promise<Lead[]> {
    if (isLive()) {
      const params = new URLSearchParams();
      if (filters?.status && filters.status !== 'all') params.set('status', filters.status);
      if (filters?.temperature && filters.temperature !== 'all') params.set('temperature', filters.temperature);
      if (filters?.consentStatus && filters.consentStatus !== 'all') params.set('consentStatus', filters.consentStatus);
      if (filters?.language && filters.language !== 'all') params.set('language', filters.language);
      if (filters?.search) params.set('search', filters.search);
      const qs = params.toString();
      return apiFetch<Lead[]>(`/leads${qs ? `?${qs}` : ''}`);
    }
    await demoDelay();
    let rows = clone(state.leads);
    if (filters?.status && filters.status !== 'all') {
      if (filters.status === 'unanswered') rows = rows.filter((l) => l.status === 'new');
      else rows = rows.filter((l) => l.status === filters.status);
    }
    if (filters?.temperature && filters.temperature !== 'all') rows = rows.filter((l) => l.temperature === filters.temperature);
    if (filters?.consentStatus && filters.consentStatus !== 'all') rows = rows.filter((l) => l.consentStatus === filters.consentStatus);
    if (filters?.language && filters.language !== 'all') rows = rows.filter((l) => l.language === filters.language);
    if (filters?.search) {
      const q = filters.search.toLowerCase();
      rows = rows.filter((l) => l.name.toLowerCase().includes(q) || l.requirement.toLowerCase().includes(q) || l.location.toLowerCase().includes(q));
    }
    return rows;
  },
  async get(id: string): Promise<Lead | undefined> {
    if (isLive()) return apiFetch<Lead>(`/leads/${encodeURIComponent(id)}`);
    await demoDelay(200);
    return clone(state.leads.find((l) => l.id === id));
  },
  async create(input: Partial<Lead> & { consentChannel?: ConsentChannel; consentPurpose?: string }): Promise<Lead> {
    if (isLive()) {
      return apiFetch<Lead>('/leads', { method: 'POST', body: JSON.stringify(input) });
    }
    await demoDelay();
    const lead: Lead = {
      id: `lead-${Date.now()}`,
      name: input.name ?? 'Unnamed lead',
      phone: input.phone ?? '',
      requirement: input.requirement ?? '',
      source: input.source ?? 'Manual entry',
      location: input.location ?? '',
      language: (input.language as Language) ?? 'English',
      score: 50, fitScore: 50, intentScore: 50, confidence: 25,
      temperature: 'unclear',
      status: 'new',
      owner: input.owner ?? 'Lakshmi',
      consentStatus: input.consentStatus ?? 'missing',
      budgetRange: input.budgetRange ?? 'Unknown',
      lastInteractionAt: new Date().toISOString(),
      createdAt: new Date().toISOString(),
      notes: input.notes,
    };
    state.leads.unshift(lead);
    return clone(lead);
  },
  async update(id: string, patch: Partial<Lead>): Promise<Lead | undefined> {
    if (isLive()) {
      return apiFetch<Lead>(`/leads/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify(patch) });
    }
    await demoDelay(200);
    const idx = state.leads.findIndex((l) => l.id === id);
    if (idx === -1) return undefined;
    state.leads[idx] = { ...state.leads[idx], ...patch };
    return clone(state.leads[idx]);
  },
  async addNote(id: string, note: string): Promise<void> {
    if (isLive()) {
      await apiFetch(`/leads/${encodeURIComponent(id)}/notes`, { method: 'POST', body: JSON.stringify({ note }) });
      return;
    }
    await demoDelay(200);
    const lead = state.leads.find((l) => l.id === id);
    if (lead) lead.notes = note;
  },
  scoreReasons(id: string): ScoreReasonsPayload {
    return demoScoreReasons[id] ?? {
      fit: ['Standard fit assessment from enquiry details'],
      intent: ['Intent estimated from limited messages'],
      confidence: ['Limited history — scored using industry priors'],
      top: [{ code: 'prior_transfer_applied', explanation: 'Scored using limited-history priors from similar handicraft businesses.' }],
    };
  },
};

export const intelligenceService = {
  async scoreLead(leadId: string) {
    if (isLive()) {
      return apiFetch<{ lead: Lead; scoringStatus: string; modelVersion: string; reasons?: ScoreReasonsPayload }>(
        `/intelligence/leads/${encodeURIComponent(leadId)}/score`,
        { method: 'POST' }
      );
    }
    await demoDelay(300);
    const lead = state.leads.find((l) => l.id === leadId);
    return { lead: clone(lead!), scoringStatus: 'demo', modelVersion: 'demo', reasons: leadService.scoreReasons(leadId) };
  },
  async reasons(leadId: string): Promise<ScoreReasonsPayload> {
    if (isLive()) {
      return apiFetch<ScoreReasonsPayload>(`/intelligence/leads/${encodeURIComponent(leadId)}/reasons`);
    }
    await demoDelay(120);
    return leadService.scoreReasons(leadId);
  },
  async accountGraph(): Promise<{ groups: AccountGroup[]; edges: AccountEdge[] }> {
    if (isLive()) {
      return apiFetch<{ groups: AccountGroup[]; edges: AccountEdge[] }>('/intelligence/account-graph');
    }
    await demoDelay(150);
    return { groups: clone(demoAccountGroups), edges: clone(demoAccountEdges) };
  },
  async fairness(): Promise<FairnessSlice[]> {
    if (isLive()) {
      return apiFetch<FairnessSlice[]>('/intelligence/fairness');
    }
    await demoDelay(150);
    return clone(demoFairness);
  },
};

export const interactionService = {
  async forLead(leadId: string): Promise<Interaction[]> {
    if (isLive()) return apiFetch<Interaction[]>(`/leads/${encodeURIComponent(leadId)}/interactions`);
    await demoDelay(150);
    return clone(state.interactions.filter((i) => i.leadId === leadId)).sort((a, b) => +new Date(b.at) - +new Date(a.at));
  },
  async conversation(leadId: string): Promise<ConversationMessage[]> {
    if (isLive()) return apiFetch<ConversationMessage[]>(`/leads/${encodeURIComponent(leadId)}/conversation`);
    await demoDelay(150);
    return clone(state.conversations.filter((c) => c.leadId === leadId));
  },
  async sendMessage(leadId: string, body: string, sender: 'owner' | 'assistant' = 'owner'): Promise<ConversationMessage> {
    if (isLive()) {
      return apiFetch<ConversationMessage>(`/leads/${encodeURIComponent(leadId)}/conversation`, {
        method: 'POST',
        body: JSON.stringify({ body, sender }),
      });
    }
    await demoDelay(200);
    const msg: ConversationMessage = { id: `m-${Date.now()}`, leadId, sender, body, at: new Date().toISOString(), status: sender === 'assistant' ? 'approved' : 'sent' };
    state.conversations.push(msg);
    return clone(msg);
  },
};

export const consentService = {
  async list(): Promise<ConsentRecord[]> {
    if (isLive()) return apiFetch<ConsentRecord[]>('/compliance/consents');
    await demoDelay();
    return clone(state.consents);
  },
  async updateStatus(id: string, status: ConsentRecord['status']): Promise<void> {
    if (isLive()) {
      await apiFetch(`/compliance/consents/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify({ status }) });
      return;
    }
    await demoDelay(200);
    const rec = state.consents.find((c) => c.id === id);
    if (rec) {
      rec.status = status;
      rec.grantedAt = status === 'granted' ? new Date().toISOString() : rec.grantedAt;
      rec.withdrawnAt = status === 'withdrawn' ? new Date().toISOString() : rec.withdrawnAt;
    }
  },
};

export const preflightService = {
  async check(opts: { consentStatus: string; channel: ConsentChannel; messagesLast7Days: number; hourOfDay: number; suppressed: boolean; contactName?: string }): Promise<PreflightResult> {
    if (isLive()) {
      return apiFetch<PreflightResult>('/compliance/preflight', { method: 'POST', body: JSON.stringify(opts) });
    }
    await demoDelay(350);
    const consentOk = opts.consentStatus === 'granted';
    const consentReason = consentOk
      ? 'Valid marketing consent on record for this channel.'
      : opts.consentStatus === 'missing'
        ? 'No marketing consent recorded. A service reply is allowed, but marketing sends are blocked.'
        : opts.consentStatus === 'withdrawn'
          ? 'Consent was withdrawn. This contact cannot be contacted automatically.'
          : opts.consentStatus === 'expired'
            ? 'Consent record predates the current policy version; renewal needed.'
            : 'Contact is on the suppression list.';
    const capOk = opts.messagesLast7Days < 3;
    const quietOk = opts.hourOfDay >= 8 && opts.hourOfDay < 21;
    const suppOk = !opts.suppressed;
    let decision: PreflightResult['decision'] = 'Allowed';
    if (!consentOk || !suppOk) decision = 'Blocked';
    else if (!capOk || !quietOk) decision = 'Requires owner review';
    return {
      consent: { status: opts.consentStatus, allowed: consentOk, reason: consentReason },
      frequencyCap: { allowed: capOk, reason: capOk ? 'Within cross-channel cap (max 3 marketing messages / 7 days).' : 'Cross-channel cap reached: 3 marketing messages in the last 7 days.' },
      quietHours: { allowed: quietOk, reason: quietOk ? 'Outside quiet hours (08:00–21:00 IST).' : 'Inside quiet hours 21:00–08:00 IST.' },
      suppression: { allowed: suppOk, reason: suppOk ? 'Contact is not suppressed.' : 'Contact is on the suppression list.' },
      decision,
    };
  },
};

export const followUpService = {
  async list(): Promise<FollowUp[]> {
    if (isLive()) return apiFetch<FollowUp[]>('/follow-ups');
    await demoDelay();
    return clone(state.followUps);
  },
  async approve(id: string): Promise<FollowUp | undefined> {
    if (isLive()) return apiFetch<FollowUp>(`/follow-ups/${encodeURIComponent(id)}/approve`, { method: 'POST' });
    await demoDelay(250);
    const fu = state.followUps.find((f) => f.id === id);
    if (fu) fu.status = 'scheduled';
    return fu ? clone(fu) : undefined;
  },
  async updateAction(id: string, action: FollowUp['backOffAction']): Promise<void> {
    if (isLive()) {
      await apiFetch(`/follow-ups/${encodeURIComponent(id)}/action`, { method: 'PATCH', body: JSON.stringify({ action }) });
      return;
    }
    await demoDelay(200);
    const fu = state.followUps.find((f) => f.id === id);
    if (fu) {
      fu.backOffAction = action;
      if (action === 'stop_suppress') fu.status = 'suppressed';
      if (action === 'slow_down' || action === 'pause_ask') fu.status = 'paused';
    }
  },
  async sequences(): Promise<SequenceTemplate[]> {
    if (isLive()) return apiFetch<SequenceTemplate[]>('/follow-ups/sequences');
    return clone(demoSequences);
  },
};

export const contentService = {
  async listGenerated(): Promise<GeneratedContent[]> {
    if (isLive()) return apiFetch<GeneratedContent[]>('/content');
    await demoDelay();
    return clone(state.content);
  },
  async generate(input?: ContentGenerateInput): Promise<GeneratedContent[]> {
    if (isLive()) {
      return apiFetch<GeneratedContent[]>('/content/generate', { method: 'POST', body: JSON.stringify(input ?? {}) });
    }
    await demoDelay(600);
    if (!input) return clone(state.content);
    const prod = state.products.find((p) => p.id === input.productId) ?? state.products[0];
    const story = state.brandStories[0];
    const offer = input.offerText?.trim();
    const pctMatch = offer?.match(/(\d{1,3})\s*%/);
    const discountViolated = (pctMatch ? Number(pctMatch[1]) : 0) > prod.discountLimitPct;

    const generated: GeneratedContent[] = [
      {
        id: `gc-${Date.now()}-1`, angle: 'story', headline: `${prod.name}: crafted in ${state.business.location}`,
        caption: `${story.summary} Featuring ${prod.name} (₹${prod.price}) for ${input.audience}.`,
        cta: `Reply on WhatsApp for ${input.platform} catalogue`, language: input.language, noveltyScore: 82, similarityPct: 18,
        claimStatus: prod.stock > 0 ? 'verified' : 'needs_review',
        claims: [{ text: prod.approvedClaims[0] ?? 'Brand story grounded', status: 'verified' }],
        aiDisclosure: `Suggested disclosure: "Drafted with AI using ${state.business.name} brand story."`,
      },
      {
        id: `gc-${Date.now()}-2`, angle: 'offer', headline: offer ? `${prod.name} — ${offer}` : `${prod.name} seasonal slots`,
        caption: `${input.objective} for ${input.audience}: ${prod.name} at ₹${prod.price}. ${offer || `Up to ${prod.discountLimitPct}% bulk discount permitted.`}`,
        cta: 'Message us to reserve slots', language: input.language, noveltyScore: 68, similarityPct: 32,
        claimStatus: discountViolated ? 'needs_review' : 'verified',
        claims: [{ text: offer || `Max discount ${prod.discountLimitPct}%`, status: discountViolated ? 'discount_limit' : 'verified' }],
        aiDisclosure: 'Suggested disclosure: "Offer verified against catalogue price and margin limits."',
      },
      {
        id: `gc-${Date.now()}-3`, angle: 'educational', headline: `Buyer checklist: choosing authentic ${prod.category}`,
        caption: `Before ordering ${prod.name}, verify ${prod.approvedClaims.join(' · ')}.`,
        cta: 'Save this guide & ask on WhatsApp', language: input.language, noveltyScore: 87, similarityPct: 13,
        claimStatus: 'verified', claims: [{ text: prod.approvedClaims[0] ?? 'Verified specification', status: 'verified' }],
        aiDisclosure: 'Suggested disclosure: "Educational post assisted by AI and reviewed by owner."',
      },
    ];
    state.content = generated;
    return clone(generated);
  },
  async update(id: string, patch: Partial<GeneratedContent> & { approved?: boolean }): Promise<void> {
    if (isLive()) {
      await apiFetch(`/content/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify(patch) });
      return;
    }
    await demoDelay(150);
    const idx = state.content.findIndex((c) => c.id === id);
    if (idx !== -1) state.content[idx] = { ...state.content[idx], ...patch };
  },
};

export const plannerService = {
  async list(): Promise<PlannerPost[]> {
    if (isLive()) return apiFetch<PlannerPost[]>('/planner/posts');
    await demoDelay();
    return clone(state.posts).sort((a, b) => a.date.localeCompare(b.date));
  },
  async create(post: Omit<PlannerPost, 'id'>): Promise<PlannerPost> {
    if (isLive()) return apiFetch<PlannerPost>('/planner/posts', { method: 'POST', body: JSON.stringify(post) });
    await demoDelay(200);
    const created: PlannerPost = { ...post, id: `post-${Date.now()}` };
    state.posts.push(created);
    return clone(created);
  },
  async update(id: string, patch: Partial<PlannerPost>): Promise<void> {
    if (isLive()) {
      await apiFetch(`/planner/posts/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify(patch) });
      return;
    }
    await demoDelay(150);
    const idx = state.posts.findIndex((p) => p.id === id);
    if (idx !== -1) state.posts[idx] = { ...state.posts[idx], ...patch };
  },
};

export const campaignService = {
  async list(): Promise<Campaign[]> {
    if (isLive()) return apiFetch<Campaign[]>('/campaigns');
    await demoDelay();
    return clone(state.campaigns);
  },
  async get(id: string): Promise<Campaign | undefined> {
    if (isLive()) return apiFetch<Campaign>(`/campaigns/${encodeURIComponent(id)}`);
    await demoDelay(200);
    return clone(state.campaigns.find((c) => c.id === id));
  },
  async create(camp: Omit<Campaign, 'id'>): Promise<Campaign> {
    if (isLive()) return apiFetch<Campaign>('/campaigns', { method: 'POST', body: JSON.stringify(camp) });
    await demoDelay(300);
    const created: Campaign = { ...camp, id: `cmp-${Date.now()}` };
    state.campaigns.unshift(created);
    return clone(created);
  },
};

export const productService = {
  async list(): Promise<Product[]> {
    if (isLive()) return apiFetch<Product[]>('/catalogue/products');
    await demoDelay();
    return clone(state.products);
  },
  async create(product: Omit<Product, 'id'>): Promise<Product> {
    if (isLive()) return apiFetch<Product>('/catalogue/products', { method: 'POST', body: JSON.stringify(product) });
    await demoDelay(200);
    const created: Product = { ...product, id: `p-${Date.now()}` };
    state.products.unshift(created);
    return clone(created);
  },
  async update(id: string, patch: Partial<Product>): Promise<void> {
    if (isLive()) {
      await apiFetch(`/catalogue/products/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify(patch) });
      return;
    }
    await demoDelay(150);
    const idx = state.products.findIndex((p) => p.id === id);
    if (idx !== -1) state.products[idx] = { ...state.products[idx], ...patch };
  },
};

export const brandService = {
  async get() {
    if (isLive()) {
      return apiFetch<{ business: Business; stories: BrandStory[]; extra: typeof state.brandProfileExtra }>('/brand');
    }
    await demoDelay(150);
    return { business: clone(state.business), stories: clone(state.brandStories), extra: clone(state.brandProfileExtra) };
  },
  async update(patch: { business?: Partial<Business>; extra?: Partial<typeof state.brandProfileExtra> }) {
    if (isLive()) {
      await apiFetch('/brand', { method: 'PATCH', body: JSON.stringify(patch) });
      return;
    }
    await demoDelay(200);
    if (patch.business) state.business = { ...state.business, ...patch.business };
    if (patch.extra) state.brandProfileExtra = { ...state.brandProfileExtra, ...patch.extra };
  },
  async addStory(story: Omit<BrandStory, 'id'>): Promise<BrandStory> {
    if (isLive()) return apiFetch<BrandStory>('/brand/stories', { method: 'POST', body: JSON.stringify(story) });
    await demoDelay(200);
    const created: BrandStory = { ...story, id: `bs-${Date.now()}` };
    state.brandStories.unshift(created);
    return clone(created);
  },
};

export const settingsService = {
  async get() {
    if (isLive()) {
      return apiFetch<{
        business: Business;
        settings: typeof state.settings;
        integrations?: { llmProvider: string; llmConfigured: boolean; whatsappProvider: string; whatsappConfigured: boolean; neo4jConfigured: boolean; authRequired: boolean };
      }>('/settings');
    }
    await demoDelay(150);
    return { business: clone(state.business), settings: clone(state.settings) };
  },
  async update(patch: { business?: Partial<Business>; settings?: Partial<typeof state.settings> }) {
    if (isLive()) {
      await apiFetch('/settings', { method: 'PATCH', body: JSON.stringify(patch) });
      return;
    }
    await demoDelay(200);
    if (patch.business) state.business = { ...state.business, ...patch.business };
    if (patch.settings) state.settings = { ...state.settings, ...patch.settings };
  },
};

export const analyticsService = {
  async dashboard() {
    if (isLive()) {
      return apiFetch<{
        kpis: { totalLeads: number; newLeads: number; hotLeads: number; unanswered: number; pendingApprovals: number; activeCampaigns: number; consentCoveragePct: number; consentGrantedCount: number; withdrawnCount: number; monthRevenue: number };
        funnel: { stage: string; count: number }[];
        leadTrend: { label: string; leads: number }[];
        revenueTrend: { label: string; revenue: number }[];
      }>('/analytics/dashboard');
    }
    await demoDelay(150);
    const totalLeads = state.leads.length;
    const newLeads = state.leads.filter((l) => l.status === 'new').length;
    const hotLeads = state.leads.filter((l) => l.temperature === 'hot').length;
    const consentGranted = state.consents.filter((c) => c.status === 'granted').length;
    return {
      kpis: {
        totalLeads,
        newLeads,
        hotLeads,
        unanswered: newLeads,
        pendingApprovals: state.followUps.filter((f) => f.status === 'awaiting_approval').length,
        activeCampaigns: state.campaigns.filter((c) => c.status === 'active').length,
        consentCoveragePct: state.consents.length ? Math.round((consentGranted / state.consents.length) * 100) : 0,
        consentGrantedCount: consentGranted,
        withdrawnCount: state.consents.filter((c) => c.status === 'withdrawn').length,
        monthRevenue: 61000,
      },
      funnel: [
        { stage: 'Enquiries', count: 128 },
        { stage: 'Replied', count: 104 },
        { stage: 'Qualified', count: 38 },
        { stage: 'Converted', count: 14 },
      ],
      leadTrend: demoLeadTrend,
      revenueTrend: demoRevenueTrend,
    };
  },
  async overview(days?: number) {
    if (isLive()) {
      const qs = days ? `?days=${days}` : '';
      return apiFetch<{
        daysWindow: number | null;
        kpis: { totalLeads: number; qualifiedLeads: number; conversionRatePct: number; recordedSalesRevenue: number; neverContacted: number; campaignSpend: number };
        funnel: { stage: string; count: number }[];
        sales: Sale[];
        contentSummary: { plannedPosts: number; approvedPosts: number; avgNoveltyScore: number; claimWarnings: number };
        complianceSummary: { consentCoveragePct: number; withdrawnCount: number };
      }>(`/analytics/overview${qs}`);
    }
    await demoDelay(150);
    const totalLeads = state.leads.length;
    const qualified = state.leads.filter((l) => l.status === 'qualified' || l.status === 'won').length;
    const won = state.leads.filter((l) => l.status === 'won').length;
    return {
      daysWindow: days ?? null,
      kpis: {
        totalLeads,
        qualifiedLeads: qualified,
        conversionRatePct: totalLeads ? Math.round((won / totalLeads) * 100) : 0,
        recordedSalesRevenue: state.sales.reduce((s, x) => s + x.amount, 0),
        neverContacted: state.leads.filter((l) => l.status === 'new').length,
        campaignSpend: state.campaigns.reduce((s, c) => s + c.spend, 0),
      },
      funnel: [
        { stage: 'Enquiry', count: totalLeads },
        { stage: 'First response', count: state.leads.filter((l) => l.status !== 'new').length },
        { stage: 'Qualified', count: qualified },
        { stage: 'Sale', count: won },
      ],
      sales: clone(state.sales),
      contentSummary: {
        plannedPosts: state.posts.length,
        approvedPosts: state.posts.filter((p) => p.status !== 'draft').length,
        avgNoveltyScore: state.content.length ? Math.round(state.content.reduce((s, c) => s + c.noveltyScore, 0) / state.content.length) : 0,
        claimWarnings: state.content.filter((c) => c.claimStatus !== 'verified').length,
      },
      complianceSummary: {
        consentCoveragePct: state.consents.length ? Math.round(100 * state.consents.filter((c) => c.status === 'granted').length / state.consents.length) : 0,
        withdrawnCount: state.consents.filter((c) => c.status === 'withdrawn').length,
      },
    };
  },
  async recordSale(input: { leadId: string; campaignId?: string; amount: number; attributionMethod: Sale['attributionMethod'] }): Promise<Sale> {
    if (isLive()) return apiFetch<Sale>('/analytics/sales', { method: 'POST', body: JSON.stringify(input) });
    await demoDelay(200);
    const created: Sale = { ...input, id: `s-${Date.now()}`, at: new Date().toISOString() };
    state.sales.unshift(created);
    return clone(created);
  },
};

export const salesService = {
  async list(): Promise<Sale[]> {
    if (isLive()) return apiFetch<Sale[]>('/analytics/sales');
    await demoDelay(150);
    return clone(state.sales);
  },
};

export const accountGraphService = {
  edges() { return demoAccountEdges; },
  groups() { return demoAccountGroups; },
};

export const fairnessService = {
  slices() { return demoFairness; },
};

export const auditService = {
  async list() {
    if (isLive()) return apiFetch<typeof demoAuditLog>('/compliance/audit-log');
    await demoDelay(120);
    return clone(state.auditLog);
  },
  log() { return clone(state.auditLog); },
  append(entry: Omit<(typeof demoAuditLog)[number], 'id' | 'at'>) {
    state.auditLog.unshift({ ...entry, id: `al-${Date.now()}`, at: new Date().toISOString() });
  },
};

export const copilotService = {
  async plan() {
    if (isLive()) {
      return apiFetch<{ businessName: string; location: string; catalogueCount: number; steps: { step: string; detail: string; to: string }[] }>('/copilot/plan');
    }
    await demoDelay(150);
    return {
      businessName: state.business.name,
      location: state.business.location,
      catalogueCount: state.products.length,
      steps: [
        { step: '1. Improve first-response time', detail: 'Reply to unanswered hot enquiries in Follow-up Assistant.', to: '/follow-ups' },
        { step: '2. Complete consent records', detail: 'Capture opt-in proof for missing contacts before festive broadcasts.', to: '/compliance' },
        { step: '3. Organise lead pipeline', detail: `Review Fit, Intent & Confidence tiers for ${state.leads.length} active enquiries.`, to: '/intelligence' },
        { step: '4. Prepare differentiated content', detail: 'Draft craft stories instead of generic discount flyers.', to: '/content' },
        { step: '5. Launch a small measurable campaign', detail: 'Use a 20% holdout group to verify real incremental sales.', to: '/campaigns' },
      ],
    };
  },
};

export const dataMode = DATA_MODE;
