import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import * as api from '@/services';

export const qk = {
  leads: (f?: api.LeadFilters) => ['leads', f ?? {}] as const,
  lead: (id: string) => ['lead', id] as const,
  leadInteractions: (id: string) => ['lead-interactions', id] as const,
  leadReasons: (id: string) => ['lead-reasons', id] as const,
  conversation: (id: string) => ['conversation', id] as const,
  accountGraph: () => ['account-graph'] as const,
  fairness: () => ['fairness'] as const,
  consents: () => ['consents'] as const,
  auditLog: () => ['audit-log'] as const,
  followUps: () => ['follow-ups'] as const,
  sequences: () => ['sequences'] as const,
  content: () => ['content'] as const,
  posts: () => ['posts'] as const,
  campaigns: () => ['campaigns'] as const,
  campaign: (id: string) => ['campaign', id] as const,
  products: () => ['products'] as const,
  brand: () => ['brand'] as const,
  settings: () => ['settings'] as const,
  sales: () => ['sales'] as const,
  dashboard: () => ['dashboard'] as const,
  analyticsOverview: (days?: number) => ['analytics-overview', days ?? 'all'] as const,
  copilotPlan: () => ['copilot-plan'] as const,
};

export function useDashboardSummary() {
  return useQuery({ queryKey: qk.dashboard(), queryFn: () => api.analyticsService.dashboard() });
}

export function useAnalyticsOverview(days?: number) {
  return useQuery({ queryKey: qk.analyticsOverview(days), queryFn: () => api.analyticsService.overview(days) });
}

export function useRecordSale() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (input: Parameters<typeof api.analyticsService.recordSale>[0]) => api.analyticsService.recordSale(input),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: qk.sales() });
      qc.invalidateQueries({ queryKey: ['analytics-overview'] });
      qc.invalidateQueries({ queryKey: qk.dashboard() });
    },
  });
}

export function useLeads(filters?: api.LeadFilters) {
  return useQuery({ queryKey: qk.leads(filters), queryFn: () => api.leadService.list(filters) });
}

export function useLead(id: string | undefined) {
  return useQuery({ queryKey: qk.lead(id ?? ''), queryFn: () => api.leadService.get(id!), enabled: !!id });
}

export function useLeadReasons(id: string | undefined) {
  return useQuery({ queryKey: qk.leadReasons(id ?? ''), queryFn: () => api.intelligenceService.reasons(id!), enabled: !!id });
}

export function useScoreLead() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.intelligenceService.scoreLead(id),
    onSuccess: (_d, id) => {
      qc.invalidateQueries({ queryKey: ['leads'] });
      qc.invalidateQueries({ queryKey: qk.lead(id) });
      qc.invalidateQueries({ queryKey: qk.leadReasons(id) });
    },
  });
}

export function useAccountGraph() {
  return useQuery({ queryKey: qk.accountGraph(), queryFn: () => api.intelligenceService.accountGraph() });
}

export function useFairness() {
  return useQuery({ queryKey: qk.fairness(), queryFn: () => api.intelligenceService.fairness() });
}

export function useLeadInteractions(id: string | undefined) {
  return useQuery({ queryKey: qk.leadInteractions(id ?? ''), queryFn: () => api.interactionService.forLead(id!), enabled: !!id });
}

export function useConversation(leadId: string | undefined) {
  return useQuery({ queryKey: qk.conversation(leadId ?? ''), queryFn: () => api.interactionService.conversation(leadId!), enabled: !!leadId });
}

export function useConsents() {
  return useQuery({ queryKey: qk.consents(), queryFn: () => api.consentService.list() });
}

export function useAuditLog() {
  return useQuery({ queryKey: qk.auditLog(), queryFn: () => api.auditService.list() });
}

export function useFollowUps() {
  return useQuery({ queryKey: qk.followUps(), queryFn: () => api.followUpService.list() });
}

export function useFollowUpSequences() {
  return useQuery({ queryKey: qk.sequences(), queryFn: () => api.followUpService.sequences() });
}

export function useGeneratedContent() {
  return useQuery({ queryKey: qk.content(), queryFn: () => api.contentService.listGenerated() });
}

export function useGenerateContent() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (input?: api.ContentGenerateInput) => api.contentService.generate(input),
    onSuccess: () => qc.invalidateQueries({ queryKey: qk.content() }),
  });
}

export function useUpdateGeneratedContent() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, patch }: { id: string; patch: Partial<import('@/types').GeneratedContent> & { approved?: boolean } }) =>
      api.contentService.update(id, patch),
    onSuccess: () => qc.invalidateQueries({ queryKey: qk.content() }),
  });
}

export function usePosts() {
  return useQuery({ queryKey: qk.posts(), queryFn: () => api.plannerService.list() });
}

export function useCreatePost() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (post: Omit<import('@/types').PlannerPost, 'id'>) => api.plannerService.create(post),
    onSuccess: () => qc.invalidateQueries({ queryKey: qk.posts() }),
  });
}

export function useUpdatePost() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, patch }: { id: string; patch: Partial<import('@/types').PlannerPost> }) => api.plannerService.update(id, patch),
    onSuccess: () => qc.invalidateQueries({ queryKey: qk.posts() }),
  });
}

export function useCampaigns() {
  return useQuery({ queryKey: qk.campaigns(), queryFn: () => api.campaignService.list() });
}

export function useCampaign(id: string | undefined) {
  return useQuery({ queryKey: qk.campaign(id ?? ''), queryFn: () => api.campaignService.get(id!), enabled: !!id });
}

export function useCreateCampaign() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (camp: Omit<import('@/types').Campaign, 'id'>) => api.campaignService.create(camp),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: qk.campaigns() });
      qc.invalidateQueries({ queryKey: qk.auditLog() });
      qc.invalidateQueries({ queryKey: qk.dashboard() });
    },
  });
}

export function useProducts() {
  return useQuery({ queryKey: qk.products(), queryFn: () => api.productService.list() });
}

export function useCreateProduct() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (product: Omit<import('@/types').Product, 'id'>) => api.productService.create(product),
    onSuccess: () => qc.invalidateQueries({ queryKey: qk.products() }),
  });
}

export function useUpdateProduct() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, patch }: { id: string; patch: Partial<import('@/types').Product> }) => api.productService.update(id, patch),
    onSuccess: () => qc.invalidateQueries({ queryKey: qk.products() }),
  });
}

export function useBrand() {
  return useQuery({ queryKey: qk.brand(), queryFn: () => api.brandService.get() });
}

export function useUpdateBrand() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (patch: Parameters<typeof api.brandService.update>[0]) => api.brandService.update(patch),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: qk.brand() });
      qc.invalidateQueries({ queryKey: qk.copilotPlan() });
    },
  });
}

export function useAddBrandStory() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (story: Omit<import('@/types').BrandStory, 'id'>) => api.brandService.addStory(story),
    onSuccess: () => qc.invalidateQueries({ queryKey: qk.brand() }),
  });
}

export function useSettings() {
  return useQuery({ queryKey: qk.settings(), queryFn: () => api.settingsService.get() });
}

export function useUpdateSettings() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (patch: Parameters<typeof api.settingsService.update>[0]) => api.settingsService.update(patch),
    onSuccess: () => qc.invalidateQueries({ queryKey: qk.settings() }),
  });
}

export function useSales() {
  return useQuery({ queryKey: qk.sales(), queryFn: () => api.salesService.list() });
}

export function useCopilotPlan() {
  return useQuery({ queryKey: qk.copilotPlan(), queryFn: () => api.copilotService.plan() });
}

export function useUpdateConsent() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, status }: { id: string; status: import('@/types').ConsentRecord['status'] }) => api.consentService.updateStatus(id, status),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: qk.consents() });
      qc.invalidateQueries({ queryKey: ['leads'] });
      qc.invalidateQueries({ queryKey: qk.auditLog() });
      qc.invalidateQueries({ queryKey: qk.dashboard() });
    },
  });
}

export function useUpdateLead() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, patch }: { id: string; patch: Partial<import('@/types').Lead> }) => api.leadService.update(id, patch),
    onSuccess: (_d, v) => {
      qc.invalidateQueries({ queryKey: ['leads'] });
      qc.invalidateQueries({ queryKey: qk.lead(v.id) });
      qc.invalidateQueries({ queryKey: qk.leadInteractions(v.id) });
      qc.invalidateQueries({ queryKey: qk.dashboard() });
    },
  });
}

export function useCreateLead() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (input: Parameters<typeof api.leadService.create>[0]) => api.leadService.create(input),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['leads'] });
      qc.invalidateQueries({ queryKey: qk.consents() });
      qc.invalidateQueries({ queryKey: qk.dashboard() });
    },
  });
}

export function useApproveFollowUp() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.followUpService.approve(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: qk.followUps() });
      qc.invalidateQueries({ queryKey: qk.auditLog() });
    },
  });
}

export function useUpdateFollowUpAction() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, action }: { id: string; action: import('@/types').FollowUp['backOffAction'] }) => api.followUpService.updateAction(id, action),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: qk.followUps() });
      qc.invalidateQueries({ queryKey: qk.auditLog() });
    },
  });
}

export function useSendMessage(leadId: string | undefined) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ body, sender }: { body: string; sender?: 'owner' | 'assistant' }) =>
      api.interactionService.sendMessage(leadId!, body, sender),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: qk.conversation(leadId ?? '') });
      qc.invalidateQueries({ queryKey: qk.leadInteractions(leadId ?? '') });
      qc.invalidateQueries({ queryKey: qk.auditLog() });
    },
  });
}
