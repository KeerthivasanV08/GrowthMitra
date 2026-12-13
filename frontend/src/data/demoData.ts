import { daysAgo, daysAhead } from '@/lib/format';
import type {
  AccountEdge, AccountGroup, Campaign, ConsentRecord, ConversationMessage,
  FollowUp, FairnessSlice, Interaction, PlannerPost, Product, BrandStory, GeneratedContent, Sale, Lead, SequenceTemplate,
} from '@/types';

// ------------------------------------------------------------------
// DEMO DATA — synthetic records for "Ananya Handicrafts", Tamil Nadu.
// All names, numbers and metrics are fictitious.
// ------------------------------------------------------------------

export const demoBusiness = {
  id: 'biz-1',
  name: 'Ananya Handicrafts',
  type: 'Handicrafts and local products',
  location: 'Madurai, Tamil Nadu',
  primaryLanguage: 'Tamil',
  secondaryLanguages: ['English', 'Tanglish'],
  ownerName: 'Lakshmi',
};

export const demoLeads: Lead[] = [
  { id: 'lead-1', name: 'Karthik Raja', phone: '+91 98400 11201', requirement: 'Bulk brass lamps for wedding gift hampers (25 pcs)', source: 'WhatsApp', location: 'Madurai', language: 'Tamil', score: 86, fitScore: 82, intentScore: 91, confidence: 78, temperature: 'hot', status: 'qualified', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹40,000–60,000', lastInteractionAt: daysAgo(0.2), createdAt: daysAgo(6), groupId: 'grp-1' },
  { id: 'lead-2', name: 'Meena Sundaram', phone: '+91 94445 20302', requirement: 'Handwoven silk cushion covers for boutique', source: 'Instagram', location: 'Chennai', language: 'Tanglish', score: 74, fitScore: 80, intentScore: 66, confidence: 70, temperature: 'warm', status: 'contacted', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹15,000–25,000', lastInteractionAt: daysAgo(1), createdAt: daysAgo(9), groupId: 'grp-2' },
  { id: 'lead-3', name: 'Arun Prasad', phone: '+91 98765 33041', requirement: 'Corporate Diwali gift boxes (100 units)', source: 'Referral', location: 'Coimbatore', language: 'English', score: 81, fitScore: 76, intentScore: 84, confidence: 74, temperature: 'hot', status: 'contacted', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹80,000+', lastInteractionAt: daysAgo(2), createdAt: daysAgo(12), groupId: 'grp-3' },
  { id: 'lead-4', name: 'Divya Krishnan', phone: '+91 90031 45067', requirement: 'Terracotta jewellery for college fest stall', source: 'Facebook', location: 'Trichy', language: 'Tamil', score: 58, fitScore: 62, intentScore: 55, confidence: 48, temperature: 'warm', status: 'new', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹8,000–12,000', lastInteractionAt: daysAgo(3), createdAt: daysAgo(3), groupId: 'grp-2' },
  { id: 'lead-5', name: 'Rahul Verma', phone: '+91 98111 56489', requirement: 'Wooden chess boards, custom engraving', source: 'WhatsApp', location: 'Delhi', language: 'Hinglish', score: 69, fitScore: 71, intentScore: 64, confidence: 66, temperature: 'warm', status: 'contacted', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹20,000–30,000', lastInteractionAt: daysAgo(5), createdAt: daysAgo(15) },
  { id: 'lead-6', name: 'Priya Mohan', phone: '+91 99625 60917', requirement: 'Gift hamper enquiry, price list requested twice', source: 'Instagram', location: 'Madurai', language: 'Tamil', score: 79, fitScore: 74, intentScore: 83, confidence: 71, temperature: 'hot', status: 'new', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹10,000–20,000', lastInteractionAt: daysAgo(0.5), createdAt: daysAgo(1), groupId: 'grp-1' },
  { id: 'lead-7', name: 'Suresh Kumar', phone: '+91 94866 70123', requirement: 'Bamboo baskets for farm shop display', source: 'Walk-in', location: 'Theni', language: 'Tamil', score: 44, fitScore: 60, intentScore: 32, confidence: 40, temperature: 'cold', status: 'contacted', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹5,000–8,000', lastInteractionAt: daysAgo(14), createdAt: daysAgo(21) },
  { id: 'lead-8', name: 'Anita Joseph', phone: '+91 96334 80789', requirement: 'Hand-painted wall plates for cafe decor', source: 'Facebook', location: 'Kochi', language: 'English', score: 63, fitScore: 66, intentScore: 58, confidence: 55, temperature: 'warm', status: 'contacted', owner: 'Lakshmi', consentStatus: 'expired', budgetRange: '₹12,000–18,000', lastInteractionAt: daysAgo(8), createdAt: daysAgo(18) },
  { id: 'lead-9', name: 'Vignesh S', phone: '+91 97510 90234', requirement: 'Return gifts for housewarming (40 sets)', source: 'Referral', location: 'Sivagangai', language: 'Tanglish', score: 71, fitScore: 68, intentScore: 72, confidence: 62, temperature: 'warm', status: 'qualified', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹25,000–35,000', lastInteractionAt: daysAgo(4), createdAt: daysAgo(11), groupId: 'grp-3' },
  { id: 'lead-10', name: 'Fatima Begum', phone: '+91 93458 10345', requirement: 'Bulk enquiry: jute bags with block print', source: 'WhatsApp', location: 'Madurai', language: 'Tamil', score: 77, fitScore: 73, intentScore: 79, confidence: 68, temperature: 'hot', status: 'new', owner: 'Lakshmi', consentStatus: 'missing', budgetRange: '₹30,000–45,000', lastInteractionAt: daysAgo(0.1), createdAt: daysAgo(0.2) },
  { id: 'lead-11', name: 'Ganesh Iyer', phone: '+91 98407 20456', requirement: 'Bronze urli bowls for hotel lobby', source: 'Instagram', location: 'Madurai', language: 'English', score: 55, fitScore: 70, intentScore: 40, confidence: 52, temperature: 'unclear', status: 'contacted', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: 'Unknown', lastInteractionAt: daysAgo(10), createdAt: daysAgo(13) },
  { id: 'lead-12', name: 'Deepa Nair', phone: '+91 90251 30567', requirement: 'Chettinad cotton sarees, wholesale', source: 'Referral', location: 'Pudukkottai', language: 'Tamil', score: 90, fitScore: 88, intentScore: 92, confidence: 84, temperature: 'hot', status: 'qualified', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹60,000+', lastInteractionAt: daysAgo(0.7), createdAt: daysAgo(5), groupId: 'grp-2' },
  { id: 'lead-13', name: 'Manoj Kumar', phone: '+91 95977 40678', requirement: ' enquiry about pricing, no reply after quotation', source: 'WhatsApp', location: 'Dindigul', language: 'Tamil', score: 38, fitScore: 55, intentScore: 25, confidence: 45, temperature: 'cold', status: 'lost', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹6,000–9,000', lastInteractionAt: daysAgo(25), createdAt: daysAgo(30) },
  { id: 'lead-14', name: 'Sarala Devi', phone: '+91 94431 50789', requirement: 'Kolam stencils and traditional decor', source: 'Facebook', location: 'Madurai', language: 'Tamil', score: 67, fitScore: 65, intentScore: 66, confidence: 58, temperature: 'warm', status: 'won', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹18,000–22,000', lastInteractionAt: daysAgo(6), createdAt: daysAgo(16) },
  { id: 'lead-15', name: 'Vikram Singh', phone: '+91 98993 60891', requirement: 'Marble inlay coasters for gifting company', source: 'Referral', location: 'Jaipur', language: 'Hindi', score: 72, fitScore: 69, intentScore: 74, confidence: 64, temperature: 'warm', status: 'new', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹35,000–50,000', lastInteractionAt: daysAgo(1.5), createdAt: daysAgo(2) },
  { id: 'lead-16', name: 'Nithya Balaji', phone: '+91 95001 70123', requirement: 'Silk thread bangles in bulk for online resell', source: 'Instagram', location: 'Chennai', language: 'Tanglish', score: 61, fitScore: 64, intentScore: 57, confidence: 50, temperature: 'warm', status: 'new', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹10,000–15,000', lastInteractionAt: daysAgo(2.5), createdAt: daysAgo(4) },
  { id: 'lead-17', name: 'Mohan Das', phone: '+91 94449 80234', requirement: 'Antique-style door handles restoration project', source: 'Walk-in', location: 'Madurai', language: 'Tamil', score: 49, fitScore: 58, intentScore: 38, confidence: 42, temperature: 'unclear', status: 'contacted', owner: 'Lakshmi', consentStatus: 'withdrawn', budgetRange: 'Unknown', lastInteractionAt: daysAgo(9), createdAt: daysAgo(20) },
  { id: 'lead-18', name: 'Rekha Sharma', phone: '+91 98688 90456', requirement: 'Handicraft subscription box partnership', source: 'Referral', location: 'Bengaluru', language: 'English', score: 83, fitScore: 79, intentScore: 85, confidence: 76, temperature: 'hot', status: 'contacted', owner: 'Lakshmi', consentStatus: 'granted', budgetRange: '₹70,000+', lastInteractionAt: daysAgo(0.3), createdAt: daysAgo(7) },
];

export const demoInteractions: Interaction[] = [
  { id: 'int-1', leadId: 'lead-1', type: 'message_received', direction: 'inbound', summary: 'Asked for quotation on 25 brass lamps', at: daysAgo(0.2), language: 'Tamil' },
  { id: 'int-2', leadId: 'lead-1', type: 'message_sent', direction: 'outbound', summary: 'Quotation shared', at: daysAgo(1.8), language: 'Tamil' },
  { id: 'int-3', leadId: 'lead-6', type: 'message_received', direction: 'inbound', summary: 'Requested price list (second time)', at: daysAgo(0.5), language: 'Tamil' },
  { id: 'int-4', leadId: 'lead-10', type: 'message_received', direction: 'inbound', summary: 'New enquiry: jute bags with block print', at: daysAgo(0.1), language: 'Tamil' },
  { id: 'int-5', leadId: 'lead-12', type: 'message_received', direction: 'inbound', summary: 'Asked for wholesale catalogue', at: daysAgo(0.7), language: 'Tamil' },
  { id: 'int-6', leadId: 'lead-18', type: 'message_received', direction: 'inbound', summary: 'Replied to partnership proposal, wants a call', at: daysAgo(0.3), language: 'English' },
  { id: 'int-7', leadId: 'lead-14', type: 'status_change', direction: 'internal', summary: 'Lead marked as won — ₹20,500 order', at: daysAgo(6), actor: 'Lakshmi' },
  { id: 'int-8', leadId: 'lead-3', type: 'message_sent', direction: 'outbound', summary: 'Follow-up sent after quotation', at: daysAgo(2), language: 'English' },
  { id: 'int-9', leadId: 'lead-2', type: 'campaign_interaction', direction: 'inbound', summary: 'Clicked campaign offer link (Pongal collection)', at: daysAgo(1) },
  { id: 'int-10', leadId: 'lead-9', type: 'status_change', direction: 'internal', summary: 'Status changed to Qualified', at: daysAgo(4), actor: 'Lakshmi' },
  { id: 'int-11', leadId: 'lead-13', type: 'status_change', direction: 'internal', summary: 'Lead marked as lost — chose local vendor', at: daysAgo(25), actor: 'Lakshmi' },
  { id: 'int-12', leadId: 'lead-5', type: 'message_sent', direction: 'outbound', summary: 'Sent engraving samples photo', at: daysAgo(5), language: 'Hinglish' },
  { id: 'int-13', leadId: 'lead-15', type: 'message_received', direction: 'inbound', summary: 'New enquiry via referral — coasters', at: daysAgo(1.5), language: 'Hindi' },
];

export const demoScoreReasons: Record<string, { fit: string[]; intent: string[]; confidence: string[]; top: { code: string; explanation: string }[] }> = {
  'lead-1': {
    fit: ['Bulk gifting requirement matches wedding-hamper products', 'Budget overlaps with past successful orders'],
    intent: ['Asked for pricing twice.', 'Replied quickly to the quotation.'],
    confidence: ['Two recent conversations on record', 'Consent granted on WhatsApp'],
    top: [
      { code: 'repeat_price_request', explanation: 'Asked for pricing twice.' },
      { code: 'fast_quote_reply', explanation: 'Replied quickly to the quotation.' },
      { code: 'similar_past_won', explanation: 'Similar requirements were seen in previous successful enquiries.' },
    ],
  },
  'lead-12': {
    fit: ['Wholesale saree requirement matches catalogue top-sellers', 'Referral source has converted before'],
    intent: ['Asked for wholesale catalogue within first day', 'Message frequency indicates active buying'],
    confidence: ['Referral evidence from an existing customer', 'Direct phone conversation on record'],
    top: [
      { code: 'catalogue_request', explanation: 'Requested the wholesale catalogue immediately.' },
      { code: 'referral_conversion_history', explanation: 'This referral source produced a previous sale.' },
      { code: 'budget_match', explanation: 'Stated budget is above average order value.' },
    ],
  },
  'lead-10': {
    fit: ['Bulk jute bag requirement matches farm-shop products'],
    intent: ['New enquiry with specific quantity mentioned'],
    confidence: ['Limited information: only one message so far', 'Uses limited-history priors from similar handicraft businesses'],
    top: [
      { code: 'new_bulk_enquiry', explanation: 'Mentioned a bulk quantity in the first message.' },
      { code: 'prior_transfer_applied', explanation: 'Scored using industry priors because history for this business is limited.' },
      { code: 'single_message_evidence', explanation: 'Only one message on record; confidence will improve with replies.' },
    ],
  },
};

export const demoAccountGroups: AccountGroup[] = [
  { id: 'grp-1', name: 'Raja household', type: 'household', members: ['lead-1', 'lead-6'] },
  { id: 'grp-2', name: 'Sundaram Textiles', type: 'organisation', members: ['lead-2', 'lead-12'] },
  { id: 'grp-3', name: 'Coimbatore referral circle', type: 'referral', members: ['lead-3', 'lead-9'] },
];

export const demoAccountEdges: AccountEdge[] = [
  { from: 'grp-1', to: 'lead-1', relationship: 'Same household phone suffix', evidenceConfidence: 'high' },
  { from: 'grp-1', to: 'lead-6', relationship: 'Same household phone suffix', evidenceConfidence: 'high' },
  { from: 'grp-2', to: 'lead-2', relationship: 'Shared company domain in email enquiry', evidenceConfidence: 'medium' },
  { from: 'grp-2', to: 'lead-12', relationship: 'Mentioned same organisation in conversation', evidenceConfidence: 'medium' },
  { from: 'grp-3', to: 'lead-3', relationship: 'Referred by same existing customer', evidenceConfidence: 'high' },
  { from: 'grp-3', to: 'lead-9', relationship: 'Referred by same existing customer', evidenceConfidence: 'high' },
];

export const demoConsentRecords: ConsentRecord[] = [
  { id: 'c-1', contactName: 'Karthik Raja', phone: '+91 98400 11201', purpose: 'Marketing offers', channel: 'whatsapp', status: 'granted', grantedAt: daysAgo(6), method: 'Opt-in reply on WhatsApp', policyVersion: 'v2.1', withdrawnAt: null, evidenceRef: 'WA-MSG-88213' },
  { id: 'c-2', contactName: 'Meena Sundaram', phone: '+91 94445 20302', purpose: 'Marketing offers', channel: 'whatsapp', status: 'granted', grantedAt: daysAgo(9), method: 'Opt-in reply on WhatsApp', policyVersion: 'v2.1', withdrawnAt: null, evidenceRef: 'WA-MSG-87100' },
  { id: 'c-3', contactName: 'Fatima Begum', phone: '+91 93458 10345', purpose: 'Marketing offers', channel: 'whatsapp', status: 'missing', grantedAt: null, method: '—', policyVersion: 'v2.1', withdrawnAt: null, evidenceRef: '—' },
  { id: 'c-4', contactName: 'Anita Joseph', phone: '+91 96334 80789', purpose: 'Marketing offers', channel: 'whatsapp', status: 'expired', grantedAt: daysAgo(400), method: 'In-store form', policyVersion: 'v1.0', withdrawnAt: null, evidenceRef: 'FORM-1042' },
  { id: 'c-5', contactName: 'Mohan Das', phone: '+91 94449 80234', purpose: 'Marketing offers', channel: 'whatsapp', status: 'withdrawn', grantedAt: daysAgo(20), method: 'Opt-in reply on WhatsApp', policyVersion: 'v2.1', withdrawnAt: daysAgo(8), evidenceRef: 'WA-MSG-85411' },
  { id: 'c-6', contactName: 'Arun Prasad', phone: '+91 98765 33041', purpose: 'Marketing offers', channel: 'sms', status: 'granted', grantedAt: daysAgo(12), method: 'Verbal, recorded in notes', policyVersion: 'v2.1', withdrawnAt: null, evidenceRef: 'NOTE-330' },
  { id: 'c-7', contactName: 'Rahul Verma', phone: '+91 98111 56489', purpose: 'Marketing offers', channel: 'whatsapp', status: 'granted', grantedAt: daysAgo(15), method: 'Opt-in reply on WhatsApp', policyVersion: 'v2.1', withdrawnAt: null, evidenceRef: 'WA-MSG-84990' },
  { id: 'c-8', contactName: 'Deepa Nair', phone: '+91 90251 30567', purpose: 'Marketing offers', channel: 'whatsapp', status: 'granted', grantedAt: daysAgo(5), method: 'Opt-in reply on WhatsApp', policyVersion: 'v2.1', withdrawnAt: null, evidenceRef: 'WA-MSG-88002' },
  { id: 'c-9', contactName: 'Suresh Kumar', phone: '+91 94866 70123', purpose: 'Marketing offers', channel: 'sms', status: 'missing', grantedAt: null, method: '—', policyVersion: 'v2.1', withdrawnAt: null, evidenceRef: '—' },
  { id: 'c-10', contactName: 'Divya Krishnan', phone: '+91 90031 45067', purpose: 'Marketing offers', channel: 'whatsapp', status: 'granted', grantedAt: daysAgo(3), method: 'Opt-in reply on WhatsApp', policyVersion: 'v2.1', withdrawnAt: null, evidenceRef: 'WA-MSG-88555' },
];

export const demoFollowUps: FollowUp[] = [
  { id: 'fu-1', leadId: 'lead-1', recommendedAction: 'Send quotation follow-up', reason: 'Quotation opened but unanswered for 6 hours', status: 'awaiting_approval', fatigueScore: 15, backOffAction: 'continue', language: 'Tamil', lastMessageAt: daysAgo(0.2), lastMessage: 'Quotation for 25 brass lamps received, will confirm by tomorrow.' },
  { id: 'fu-2', leadId: 'lead-6', recommendedAction: 'Send price list', reason: 'Pricing requested twice; high intent', status: 'awaiting_approval', fatigueScore: 20, backOffAction: 'continue', language: 'Tamil', lastMessageAt: daysAgo(0.5), lastMessage: 'Can you send the gift hamper price list again?' },
  { id: 'fu-3', leadId: 'lead-10', recommendedAction: 'First response — welcome message', reason: 'New enquiry waiting; consent for marketing missing, service reply allowed', status: 'pending', fatigueScore: 0, backOffAction: 'continue', language: 'Tamil', lastMessageAt: daysAgo(0.1), lastMessage: 'Bulk jute bags enquiry — need rates for 200 pieces.' },
  { id: 'fu-4', leadId: 'lead-3', recommendedAction: 'Value-only check-in', reason: 'Two promotional follow-ups in 5 days; fatigue risk', status: 'scheduled', fatigueScore: 62, backOffAction: 'value_only', language: 'English', lastMessageAt: daysAgo(2), lastMessage: 'Following up on the corporate gift box quotation.' },
  { id: 'fu-5', leadId: 'lead-5', recommendedAction: 'Slow down follow-ups', reason: 'No reply after 3 messages; recommended slowing cadence', status: 'paused', fatigueScore: 78, backOffAction: 'slow_down', language: 'Hinglish', lastMessageAt: daysAgo(5), lastMessage: 'Sharing engraving samples, let me know your thoughts.' },
  { id: 'fu-6', leadId: 'lead-17', recommendedAction: 'Stop all automated contact', reason: 'Consent withdrawn on record; suppression applied', status: 'suppressed', fatigueScore: 0, backOffAction: 'stop_suppress', language: 'Tamil', lastMessageAt: daysAgo(9), lastMessage: 'Please stop sending me messages.' },
  { id: 'fu-7', leadId: 'lead-11', recommendedAction: 'Ask a clarifying question', reason: 'Intent unclear; owner review recommended before next send', status: 'pending', fatigueScore: 35, backOffAction: 'pause_ask', language: 'English', lastMessageAt: daysAgo(10), lastMessage: 'Interested in urli bowls, maybe.' },
  { id: 'fu-8', leadId: 'lead-12', recommendedAction: 'Send wholesale catalogue', reason: 'Catalogue requested; consent granted yesterday', status: 'awaiting_approval', fatigueScore: 10, backOffAction: 'continue', language: 'Tamil', lastMessageAt: daysAgo(0.7), lastMessage: 'Please share your wholesale saree catalogue.' },
];

export const demoConversations: ConversationMessage[] = [
  { id: 'm-1', leadId: 'lead-1', sender: 'customer', body: 'வணக்கம், திருமண வரதட்சணைக்கு 25 பித்தளை விளக்குகள் வேண்டும். விலை என்ன?', at: daysAgo(0.4), language: 'Tamil' },
  { id: 'm-2', leadId: 'lead-1', sender: 'assistant', body: 'Vanakkam! Happy to help. Sharing our brass lamp catalogue and rates shortly.', at: daysAgo(0.35), status: 'sent' },
  { id: 'm-3', leadId: 'lead-1', sender: 'owner', body: 'Quotation shared: ₹2,340 per lamp including gift packing. Total ₹58,500 for 25 pieces.', at: daysAgo(1.8), status: 'sent' },
  { id: 'm-4', leadId: 'lead-1', sender: 'customer', body: 'சரி, நாளை கணக்கு செய்து பதில் சொல்கிறேன்.', at: daysAgo(0.2), language: 'Tamil' },
  { id: 'm-5', leadId: 'lead-6', sender: 'customer', body: 'Gift hamper price list anupunga please. Marubadiyum kekren.', at: daysAgo(0.5), language: 'Tanglish' },
  { id: 'm-6', leadId: 'lead-10', sender: 'customer', body: 'ஜட்டா பைகள் 200 எண்ணிக்கைக்கு ரேட் என்ன?', at: daysAgo(0.1), language: 'Tamil' },
];

export const demoSequences: SequenceTemplate[] = [
  { id: 'seq-1', name: 'New enquiry', trigger: 'Lead created with consent granted', steps: 2, languages: ['English', 'Tamil', 'Tanglish', 'Hinglish', 'Hindi'], requiresApproval: true },
  { id: 'seq-2', name: 'Product enquiry', trigger: 'Lead shows product intent', steps: 3, languages: ['English', 'Tamil', 'Tanglish', 'Hinglish', 'Hindi'], requiresApproval: true },
  { id: 'seq-3', name: 'Quotation', trigger: 'Quotation sent, no reply in 24h', steps: 2, languages: ['English', 'Tamil'], requiresApproval: true },
  { id: 'seq-4', name: 'Appointment reminder', trigger: '24h before scheduled visit', steps: 1, languages: ['English', 'Tamil'], requiresApproval: true },
  { id: 'seq-5', name: 'Abandoned conversation', trigger: 'No reply for 3 days after enquiry', steps: 2, languages: ['English', 'Tamil', 'Hinglish'], requiresApproval: true },
  { id: 'seq-6', name: 'Customer reactivation', trigger: 'No purchase in 90 days', steps: 2, languages: ['English', 'Tamil', 'Tanglish'], requiresApproval: true },
];

export const demoProducts: Product[] = [
  { id: 'p-1', name: 'Brass Annam Lamp (large)', category: 'Brass lamps', price: 2340, stock: 42, approvedClaims: ['Hand-cast in Madurai workshop', 'Traditional Annam (swan) design'], prohibitedClaims: ['antique', 'pure brass guarantee'], discountLimitPct: 10, minMarginPct: 25, active: true },
  { id: 'p-2', name: 'Handwoven Silk Cushion Cover', category: 'Textiles', price: 680, stock: 120, approvedClaims: ['Woven on handlooms in Sivagangai', 'Silk-cotton blend'], prohibitedClaims: ['pure silk'], discountLimitPct: 15, minMarginPct: 30, active: true },
  { id: 'p-3', name: 'Terracotta Jewellery Set', category: 'Jewellery', price: 450, stock: 85, approvedClaims: ['Hand-painted terracotta beads'], prohibitedClaims: ['waterproof', 'allergy-free'], discountLimitPct: 20, minMarginPct: 35, active: true },
  { id: 'p-4', name: 'Wooden Chess Board (rosewood)', category: 'Woodcraft', price: 3200, stock: 18, approvedClaims: ['Carved rosewood with custom engraving option'], prohibitedClaims: ['tournament grade'], discountLimitPct: 10, minMarginPct: 22, active: true },
  { id: 'p-5', name: 'Chettinad Cotton Saree', category: 'Textiles', price: 1850, stock: 60, approvedClaims: ['Chettinad handloom weave'], prohibitedClaims: ['silk mark certified'], discountLimitPct: 12, minMarginPct: 28, active: true },
  { id: 'p-6', name: 'Bamboo Storage Basket', category: 'Bamboo craft', price: 380, stock: 200, approvedClaims: ['Woven by artisan collective in Theni'], prohibitedClaims: ['waterproof'], discountLimitPct: 15, minMarginPct: 30, active: true },
  { id: 'p-7', name: 'Jute Block-Print Tote Bag', category: 'Bags', price: 290, stock: 0, approvedClaims: ['Natural jute, block printed by hand'], prohibitedClaims: ['organic certified'], discountLimitPct: 15, minMarginPct: 30, active: false },
];

export const demoBrandStories: BrandStory[] = [
  { id: 'bs-1', title: 'Three generations at the brass workshop', summary: 'How Lakshmi\u2019s family workshop in Madurai has cast traditional Annam lamps since 1978, and why each piece still goes through hand-polishing.' },
  { id: 'bs-2', title: 'The artisan collective in Theni', summary: 'Meet the 14 women who weave the bamboo baskets, and how fair seasonal pricing keeps the craft alive.' },
  { id: 'bs-3', title: 'Chettinad threads', summary: 'The story behind sourcing Chettinad sarees directly from two family-run handlooms in Pudukkottai.' },
];

export const demoGeneratedContent: GeneratedContent[] = [
  {
    id: 'gc-1', angle: 'story', headline: 'The lamp that takes four hands to finish',
    caption: 'Our Annam lamps pass through four pairs of hands before they reach your doorstep — casting, filing, polishing, and the final oil test. The same workshop in Madurai has done this since 1978. This wedding season, gift a piece that carries a story. WhatsApp us to see the collection.',
    cta: 'Message us on WhatsApp for the festive catalogue', language: 'English', noveltyScore: 78, similarityPct: 22, claimStatus: 'verified',
    claims: [
      { text: 'Workshop operating since 1978', status: 'verified' },
      { text: 'Four-stage handcrafting process', status: 'verified' },
    ],
    aiDisclosure: 'Suggested disclosure: "Caption drafted with AI assistance from our brand story and verified product details."',
  },
  {
    id: 'gc-2', angle: 'offer', headline: 'Pongal hampers: early-bird bulk pricing',
    caption: 'Book your Pongal gift hampers before 5 January and get 10% off bulk orders of 20 or more pieces. Hand-woven cushion covers, terracotta sets and brass lamps — packed and labelled for gifting. Limited workshop capacity, so early bookings get priority.',
    cta: 'Reserve your hamper slots this week', language: 'Tanglish', noveltyScore: 55, similarityPct: 41, claimStatus: 'needs_review',
    claims: [
      { text: '10% off on 20+ pieces', status: 'verified' },
      { text: 'Early bookings before 5 January', status: 'price_mismatch' },
      { text: 'Limited workshop capacity', status: 'verified' },
    ],
    aiDisclosure: 'Suggested disclosure: "Offer details drafted with AI assistance; confirmed by the owner."',
  },
  {
    id: 'gc-3', angle: 'educational', headline: 'How to tell real handloom weave in 30 seconds',
    caption: 'Flip the fabric to the wrong side. Real handloom weave shows small irregularities in the thread — machine prints repeat perfectly. Pull a thread gently: handloom threads come away individually, powerloom ones snap in pairs. Save this for your next saree shopping trip. Our Chettinad cottons are woven on handlooms you can even visit.',
    cta: 'Save this guide and share it with a saree lover', language: 'English', noveltyScore: 84, similarityPct: 14, claimStatus: 'verified',
    claims: [
      { text: 'Handloom weave shows thread irregularities', status: 'verified' },
      { text: 'Chettinad cottons woven on visitable handlooms', status: 'unverified' },
    ],
    aiDisclosure: 'Suggested disclosure: "Educational content drafted with AI assistance and reviewed by the owner."',
  },
];

export const demoPlannerPosts: PlannerPost[] = [
  { id: 'post-1', date: daysAhead(1), time: '10:30', platform: 'instagram', pillar: 'brand_story', angle: 'Workshop heritage: the four-hand lamp process', language: 'English', status: 'approved', captionPreview: 'Our Annam lamps pass through four pairs of hands before they reach you…', verifiedEvent: false },
  { id: 'post-2', date: daysAhead(2), time: '17:00', platform: 'whatsapp', pillar: 'offer', angle: 'Pongal hamper early-bird booking', language: 'Tamil', status: 'draft', captionPreview: 'பொங்கல் பரிசு மூட்டைகள் — முன்பதிவு தள்ளி வைக்காதீர்கள்!', verifiedEvent: false },
  { id: 'post-3', date: daysAhead(3), time: '09:00', platform: 'instagram', pillar: 'education', angle: 'How to spot real handloom weave', language: 'English', status: 'draft', captionPreview: 'Flip the fabric to the wrong side. Real handloom weave shows…', verifiedEvent: false },
  { id: 'post-4', date: daysAhead(4), time: '18:30', platform: 'facebook', pillar: 'product', angle: 'Terracotta jewellery festive sets', language: 'Tanglish', status: 'draft', captionPreview: 'Festive terracotta sets — hand-painted, light to wear…', verifiedEvent: true },
  { id: 'post-5', date: daysAhead(6), time: '11:00', platform: 'instagram', pillar: 'customer_proof', angle: 'Sarala Devi housewarming hamper (with permission)', language: 'Tamil', status: 'approved', captionPreview: 'Customer story: 40 return gifts, packed and delivered in 3 days…', verifiedEvent: false },
  { id: 'post-6', date: daysAhead(8), time: '10:00', platform: 'facebook', pillar: 'product', angle: 'Rosewood chess boards with engraving', language: 'English', status: 'draft', captionPreview: 'Gifting something that lasts? Rosewood boards, engraved by hand…', verifiedEvent: false },
  { id: 'post-7', date: daysAhead(9), time: '16:00', platform: 'instagram', pillar: 'offer', angle: 'Weekend price-list drop for bulk buyers', language: 'Tamil', status: 'draft', captionPreview: 'Bulk ஆர்டர் பண்ணுறவங்களுக்கு special rate list…', verifiedEvent: false },
];

export const demoCampaigns: Campaign[] = [
  {
    id: 'cmp-1', name: 'Pongal Gift Hampers 2027', objective: 'increase_sales', status: 'active',
    audienceSize: 412, eligible: 336, blocked: 31, missingConsent: 45, budget: 25000, spend: 11400,
    startDate: daysAgo(10), endDate: daysAhead(11), channels: ['WhatsApp', 'SMS'], language: 'Tamil', holdoutPct: 15,
    treatmentConversions: 34, holdoutConversions: 4, attributedConversions: 38, offlineConversions: 12,
    liftEstimatePct: 41, liftCI: [12, 74], measurementStatus: 'sufficient',
    variants: [
      { id: 'v-1', text: 'Pongal special: hand-picked gift hampers for your family. முன்பதிவு தொடங்கிவிட்டது!', claimStatus: 'verified' },
      { id: 'v-2', text: 'Gift a story this Pongal — brass lamps and handloom hampers from our Madurai workshop.', claimStatus: 'verified' },
    ],
  },
  {
    id: 'cmp-2', name: 'Weekend Wholesale Catalogue Drop', objective: 'generate_enquiries', status: 'active',
    audienceSize: 188, eligible: 150, blocked: 12, missingConsent: 26, budget: 8000, spend: 5200,
    startDate: daysAgo(5), endDate: daysAhead(2), channels: ['WhatsApp'], language: 'Tanglish', holdoutPct: 20,
    treatmentConversions: 11, holdoutConversions: 3, attributedConversions: 14, offlineConversions: 3,
    liftEstimatePct: 18, liftCI: [-9, 52], measurementStatus: 'insufficient',
    variants: [{ id: 'v-3', text: 'New wholesale rate list is out. Reply CATALOGUE to get it on WhatsApp.', claimStatus: 'verified' }],
  },
  {
    id: 'cmp-3', name: 'Corporate Gifting — Q1 Outreach', objective: 'generate_enquiries', status: 'completed',
    audienceSize: 96, eligible: 82, blocked: 6, missingConsent: 8, budget: 12000, spend: 12000,
    startDate: daysAgo(45), endDate: daysAgo(20), channels: ['WhatsApp', 'Email'], language: 'English', holdoutPct: 20,
    treatmentConversions: 9, holdoutConversions: 2, attributedConversions: 11, offlineConversions: 5,
    liftEstimatePct: 55, liftCI: [8, 120], measurementStatus: 'sufficient',
    variants: [{ id: 'v-4', text: 'Corporate Diwali gifting, hand-crafted and budget-friendly. Brochure inside.', claimStatus: 'verified' }],
  },
  {
    id: 'cmp-4', name: 'Customer Reactivation — 90 days', objective: 'reactivate_customers', status: 'draft',
    audienceSize: 64, eligible: 51, blocked: 9, missingConsent: 4, budget: 5000, spend: 0,
    startDate: daysAhead(5), endDate: daysAhead(20), channels: ['WhatsApp'], language: 'Tamil', holdoutPct: 25,
    treatmentConversions: 0, holdoutConversions: 0, attributedConversions: 0, offlineConversions: 0,
    liftEstimatePct: null, liftCI: null, measurementStatus: 'insufficient',
    variants: [{ id: 'v-5', text: 'Long time! New arrivals from the workshop — take a look when free.', claimStatus: 'verified' }],
  },
];

export const demoSales: Sale[] = [
  { id: 's-1', leadId: 'lead-14', amount: 20500, at: daysAgo(6), attributionMethod: 'owner_confirmed', campaignId: 'cmp-1' },
  { id: 's-2', leadId: 'lead-1', amount: 58500, at: daysAgo(0.6), attributionMethod: 'coupon_code', campaignId: 'cmp-1' },
  { id: 's-3', leadId: 'lead-12', amount: 46250, at: daysAgo(1.2), attributionMethod: 'click_to_chat', campaignId: 'cmp-1' },
  { id: 's-4', leadId: 'lead-3', amount: 82000, at: daysAgo(2), attributionMethod: 'owner_confirmed', campaignId: 'cmp-3' },
  { id: 's-5', leadId: 'lead-18', amount: 35000, at: daysAgo(3), attributionMethod: 'tracked_number' },
  { id: 's-6', leadId: 'lead-9', amount: 28800, at: daysAgo(4), attributionMethod: 'coupon_code', campaignId: 'cmp-2' },
  { id: 's-7', leadId: 'lead-2', amount: 13600, at: daysAgo(5), attributionMethod: 'click_to_chat', campaignId: 'cmp-1' },
];

export const demoFairness: FairnessSlice[] = [
  { dimension: 'Language', value: 'Tamil', leads: 9, avgConfidence: 61, qualifiedPct: 44 },
  { dimension: 'Language', value: 'English', leads: 5, avgConfidence: 66, qualifiedPct: 40 },
  { dimension: 'Language', value: 'Tanglish', leads: 3, avgConfidence: 54, qualifiedPct: 33 },
  { dimension: 'Source', value: 'WhatsApp', leads: 5, avgConfidence: 65, qualifiedPct: 40 },
  { dimension: 'Source', value: 'Instagram', leads: 5, avgConfidence: 58, qualifiedPct: 40 },
  { dimension: 'Source', value: 'Referral', leads: 5, avgConfidence: 70, qualifiedPct: 60 },
  { dimension: 'Locality', value: 'Madurai', leads: 7, avgConfidence: 62, qualifiedPct: 43 },
  { dimension: 'Locality', value: 'Other Tamil Nadu', leads: 6, avgConfidence: 60, qualifiedPct: 33 },
  { dimension: 'Locality', value: 'Out of state', leads: 5, avgConfidence: 65, qualifiedPct: 40 },
];

export const demoConsentLedger = demoConsentRecords;

// Aggregated dashboard/chart fixtures
export const demoLeadTrend = [
  { label: 'W1', leads: 8, converted: 1 },
  { label: 'W2', leads: 12, converted: 2 },
  { label: 'W3', leads: 9, converted: 1 },
  { label: 'W4', leads: 15, converted: 3 },
  { label: 'W5', leads: 18, converted: 4 },
  { label: 'W6', leads: 14, converted: 2 },
  { label: 'W7', leads: 21, converted: 5 },
];

export const demoRevenueTrend = [
  { label: 'Jul', revenue: 42000 }, { label: 'Aug', revenue: 51000 }, { label: 'Sep', revenue: 47500 },
  { label: 'Oct', revenue: 68000 }, { label: 'Nov', revenue: 74000 }, { label: 'Dec', revenue: 61000 },
];

export const demoActivity = [
  { id: 'a-1', leadId: 'lead-10', text: 'New enquiry from Fatima Begum via WhatsApp', at: daysAgo(0.1), kind: 'lead_created' },
  { id: 'a-2', leadId: 'lead-1', text: 'Reply received from Karthik Raja (Tamil)', at: daysAgo(0.2), kind: 'reply' },
  { id: 'a-3', leadId: 'lead-18', text: 'Rekha Sharma asked for a partnership call', at: daysAgo(0.3), kind: 'reply' },
  { id: 'a-4', leadId: 'lead-6', text: 'Price list requested again by Priya Mohan', at: daysAgo(0.5), kind: 'reply' },
  { id: 'a-5', leadId: 'lead-12', text: 'Wholesale catalogue request — Deepa Nair', at: daysAgo(0.7), kind: 'reply' },
  { id: 'a-6', leadId: 'lead-14', text: 'Follow-up approved and sent to Sarala Devi', at: daysAgo(6.2), kind: 'followup' },
  { id: 'a-7', leadId: 'lead-14', text: 'Lead marked as Won — ₹20,500', at: daysAgo(6), kind: 'outcome' },
  { id: 'a-8', leadId: 'lead-2', text: 'Campaign link clicked (Pongal collection) — Meena Sundaram', at: daysAgo(1), kind: 'campaign' },
  { id: 'a-9', leadId: 'lead-13', text: 'Lead marked as Lost — chose local vendor', at: daysAgo(25), kind: 'outcome' },
];

export const demoAuditLog = [
  { id: 'al-1', actor: 'System', action: 'Message blocked', entity: 'Mohan Das (WhatsApp)', at: daysAgo(8), decision: 'Blocked', reason: 'Consent withdrawn on record; suppression rule applied.' },
  { id: 'al-2', actor: 'System', action: 'Campaign send filtered', entity: 'Pongal Gift Hampers 2027', at: daysAgo(3), decision: 'Blocked', reason: '45 contacts missing marketing consent; excluded from audience.' },
  { id: 'al-3', actor: 'Lakshmi', action: 'Consent updated', entity: 'Anita Joseph', at: daysAgo(2), decision: 'Requires review', reason: 'Consent record past policy v1.0 validity; renewal requested.' },
  { id: 'al-4', actor: 'System', action: 'Quiet hours hold', entity: 'Bulk send — 22:15 IST', at: daysAgo(1), decision: 'Blocked', reason: 'Send attempted inside quiet hours 21:00–08:00; queued for morning.' },
  { id: 'al-5', actor: 'Lakshmi', action: 'Consent granted', entity: 'Deepa Nair (WhatsApp)', at: daysAgo(5), decision: 'Allowed', reason: 'Opt-in reply captured as evidence WA-MSG-88002.' },
  { id: 'al-6', actor: 'System', action: 'Frequency cap applied', entity: 'Arun Prasad (SMS)', at: daysAgo(4), decision: 'Blocked', reason: 'Cross-channel cap: 3 marketing messages in 7 days.' },
];
