export type LeadStatus = 'new' | 'contacted' | 'qualified' | 'won' | 'lost';
export type LeadTemperature = 'hot' | 'warm' | 'cold' | 'unclear';
export type ConsentStatus = 'granted' | 'missing' | 'withdrawn' | 'expired' | 'blocked';
export type ConsentChannel = 'whatsapp' | 'sms' | 'email' | 'call' | 'in_person';
export type Language = 'English' | 'Tamil' | 'Hindi' | 'Tanglish' | 'Hinglish';

export interface Business {
  id: string;
  name: string;
  type: string;
  location: string;
  primaryLanguage: string;
  secondaryLanguages: string[];
  ownerName: string;
}

export interface Lead {
  id: string;
  name: string;
  phone: string;
  requirement: string;
  source: string;
  location: string;
  language: Language;
  score: number;
  fitScore: number;
  intentScore: number;
  confidence: number;
  temperature: LeadTemperature;
  status: LeadStatus;
  owner: string;
  consentStatus: ConsentStatus;
  budgetRange: string;
  lastInteractionAt: string;
  createdAt: string;
  groupId?: string;
  notes?: string;
}

export interface LeadScoreReason {
  code: string;
  explanation: string;
  weight: 'high' | 'medium' | 'low';
}

export interface AccountNode {
  id: string;
  label: string;
  type: 'lead' | 'household' | 'organisation' | 'referral' | 'enquiry';
  confidence: number;
}

export interface AccountEdge {
  from: string;
  to: string;
  relationship: string;
  evidenceConfidence: 'high' | 'medium' | 'low';
}

export interface AccountGroup {
  id: string;
  name: string;
  type: 'household' | 'organisation' | 'referral';
  members: string[];
}

export interface Interaction {
  id: string;
  leadId: string;
  type: 'message_sent' | 'message_received' | 'call' | 'note' | 'status_change' | 'campaign_interaction';
  summary: string;
  direction: 'inbound' | 'outbound' | 'internal';
  at: string;
  language?: Language;
  actor?: string;
}

export interface ConsentRecord {
  id: string;
  contactName: string;
  phone: string;
  purpose: string;
  channel: ConsentChannel;
  status: ConsentStatus;
  grantedAt: string | null;
  method: string;
  policyVersion: string;
  withdrawnAt: string | null;
  evidenceRef: string;
}

export interface FollowUp {
  id: string;
  leadId: string;
  recommendedAction: string;
  reason: string;
  status: 'pending' | 'awaiting_approval' | 'scheduled' | 'paused' | 'suppressed';
  fatigueScore: number;
  backOffAction: 'continue' | 'slow_down' | 'value_only' | 'pause_ask' | 'stop_suppress';
  language: Language;
  lastMessageAt: string;
  lastMessage: string;
}

export interface ConversationMessage {
  id: string;
  leadId: string;
  sender: 'customer' | 'owner' | 'assistant';
  body: string;
  at: string;
  language?: Language;
  status?: 'sent' | 'draft' | 'approved';
}

export interface SequenceTemplate {
  id: string;
  name: string;
  trigger: string;
  steps: number;
  languages: Language[];
  requiresApproval: boolean;
}

export interface BrandStory {
  id: string;
  title: string;
  summary: string;
}

export interface Product {
  id: string;
  name: string;
  category: string;
  price: number;
  stock: number;
  approvedClaims: string[];
  prohibitedClaims: string[];
  discountLimitPct: number;
  minMarginPct: number;
  active: boolean;
}

export interface GeneratedContent {
  id: string;
  angle: 'story' | 'offer' | 'educational';
  headline: string;
  caption: string;
  cta: string;
  language: Language;
  noveltyScore: number;
  similarityPct: number;
  claimStatus: 'verified' | 'needs_review' | 'unverified';
  claims: { text: string; status: 'verified' | 'unverified' | 'price_mismatch' | 'discount_limit' | 'unsupported' }[];
  aiDisclosure: string;
}

export interface PlannerPost {
  id: string;
  date: string;
  time: string;
  platform: 'instagram' | 'facebook' | 'whatsapp';
  pillar: 'product' | 'brand_story' | 'customer_proof' | 'education' | 'offer';
  angle: string;
  language: Language;
  status: 'draft' | 'approved' | 'published';
  captionPreview: string;
  verifiedEvent: boolean;
}

export interface Campaign {
  id: string;
  name: string;
  objective: 'generate_enquiries' | 'increase_sales' | 'increase_footfall' | 'reactivate_customers';
  status: 'active' | 'draft' | 'completed';
  audienceSize: number;
  eligible: number;
  blocked: number;
  missingConsent: number;
  budget: number;
  spend: number;
  startDate: string;
  endDate: string;
  channels: string[];
  language: Language;
  holdoutPct: number;
  treatmentConversions: number;
  holdoutConversions: number;
  attributedConversions: number;
  offlineConversions: number;
  liftEstimatePct: number | null;
  liftCI: [number, number] | null;
  measurementStatus: 'sufficient' | 'insufficient';
  variants: { id: string; text: string; claimStatus: string }[];
}

export interface CampaignAssignment {
  id: string;
  campaignId: string;
  leadId: string;
  group: 'treatment' | 'holdout';
  variantId: string;
}

export interface Sale {
  id: string;
  leadId: string;
  amount: number;
  at: string;
  attributionMethod: 'coupon_code' | 'click_to_chat' | 'tracked_number' | 'upi_ref' | 'owner_confirmed';
  campaignId?: string;
}

export interface KpiCardData {
  label: string;
  value: string;
  trend?: string;
  trendPositive?: boolean;
  hint?: string;
}

export interface ActionRecommendation {
  id: string;
  title: string;
  why: string;
  priority: 'high' | 'medium' | 'low';
  module: string;
  cta: string;
  href: string;
}

export interface FairnessSlice {
  dimension: string;
  value: string;
  leads: number;
  avgConfidence: number;
  qualifiedPct: number;
}
