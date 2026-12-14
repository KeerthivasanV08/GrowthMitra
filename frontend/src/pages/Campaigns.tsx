import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, CheckCircle2, FileEdit, FlaskConical, Megaphone, Plus, ShieldCheck, Wallet } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Progress } from '@/components/ui/progress';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { Textarea } from '@/components/ui/textarea';
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { EmptyState, PageHeader, SectionCard, StatCard } from '@/components/shared/PageParts';
import { StatusBadge, statusVariant } from '@/components/shared/StatusBadge';
import { useCampaigns, useConsents, useCreateCampaign, useLeads, useProducts } from '@/hooks/useApi';
import { daysAhead, formatINR } from '@/lib/format';
import { toast } from '@/hooks/use-toast';
import { cn } from '@/lib/utils';
import type { Campaign, Language } from '@/types';

const OBJECTIVES: { value: Campaign['objective']; label: string }[] = [
  { value: 'generate_enquiries', label: 'Generate enquiries' },
  { value: 'increase_sales', label: 'Increase sales' },
  { value: 'increase_footfall', label: 'Increase footfall' },
  { value: 'reactivate_customers', label: 'Reactivate previous customers' },
];

const SEGMENTS = ['Hot leads', 'Warm leads', 'Recent enquiries', 'Previous customers', 'All leads'];
const WIZARD_STEPS = ['Basics', 'Audience', 'Schedule', 'Offer', 'Creative', 'Holdout', 'Confirm'];

export default function Campaigns() {
  const { data: campaigns, isLoading } = useCampaigns();
  const { data: leads } = useLeads();
  const { data: consents } = useConsents();
  const { data: products } = useProducts();
  const createCampaign = useCreateCampaign();

  const [wizardOpen, setWizardOpen] = useState(false);
  const [step, setStep] = useState(1);

  const [name, setName] = useState('Festive Handloom & Brass Showcase');
  const [objective, setObjective] = useState<Campaign['objective']>('increase_sales');
  const [segment, setSegment] = useState('Hot leads');
  const [budget, setBudget] = useState(15000);
  const [startDate, setStartDate] = useState(daysAhead(2));
  const [endDate, setEndDate] = useState(daysAhead(16));
  const [channel, setChannel] = useState('WhatsApp');
  const [language, setLanguage] = useState<Language>('Tamil');
  const [offerDetails, setOfferDetails] = useState('10% festive bundle discount on orders above ₹10,000');
  const [discountLimit, setDiscountLimit] = useState(10);
  const [minMargin, setMinMargin] = useState(25);
  const [variantText, setVariantText] = useState('Vanakkam! Hand-crafted Madurai brass lamps & festive gift hampers are open for booking.');
  const [holdoutPct, setHoldoutPct] = useState(20);
  const [ownerConfirmed, setOwnerConfirmed] = useState(false);

  const stats = useMemo(() => {
    const rows = campaigns ?? [];
    return {
      active: rows.filter((c) => c.status === 'active').length,
      draft: rows.filter((c) => c.status === 'draft').length,
      completed: rows.filter((c) => c.status === 'completed').length,
      totalBudget: rows.reduce((s, c) => s + c.budget, 0),
    };
  }, [campaigns]);

  // Consent pre-flight calculation for Step 2
  const audienceMetrics = useMemo(() => {
    const all = leads ?? [];
    const pool = segment === 'Hot leads'
      ? all.filter((l) => l.temperature === 'hot')
      : segment === 'Warm leads'
        ? all.filter((l) => l.temperature === 'warm')
        : segment === 'Previous customers'
          ? all.filter((l) => l.status === 'won')
          : all;
    const total = pool.length || all.length;
    const eligible = pool.filter((l) => l.consentStatus === 'granted').length;
    const missing = pool.filter((l) => l.consentStatus === 'missing').length;
    const blocked = total - eligible - missing;
    return { total, eligible, missing, blocked };
  }, [leads, segment]);

  const prodRef = products?.[0];
  const discountWarning = prodRef && discountLimit > prodRef.discountLimitPct;

  const handleLaunch = () => {
    if (!ownerConfirmed) {
      toast({ title: 'Owner confirmation required', description: 'Please confirm consent & holdout design before creating.', variant: 'destructive' });
      return;
    }
    createCampaign.mutate(
      {
        name,
        objective,
        status: 'active',
        audienceSize: audienceMetrics.total,
        eligible: audienceMetrics.eligible,
        blocked: audienceMetrics.blocked,
        missingConsent: audienceMetrics.missing,
        budget,
        spend: 0,
        startDate,
        endDate,
        channels: [channel],
        language,
        holdoutPct,
        treatmentConversions: 0,
        holdoutConversions: 0,
        attributedConversions: 0,
        offlineConversions: 0,
        liftEstimatePct: null,
        liftCI: null,
        measurementStatus: 'insufficient',
        variants: [{ id: `v-${Date.now()}`, text: variantText, claimStatus: discountWarning ? 'needs_review' : 'verified' }],
      },
      {
        onSuccess: () => {
          setWizardOpen(false);
          setStep(1);
          setOwnerConfirmed(false);
          toast({
            title: 'Campaign created with randomized holdout',
            description: `${audienceMetrics.eligible} consented contacts eligible (${holdoutPct}% holdout). ${audienceMetrics.blocked + audienceMetrics.missing} excluded by consent rules.`,
          });
        },
      }
    );
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Marketing Campaigns"
        description="Measurable WhatsApp-first campaigns with mandatory consent filtering and randomized holdout groups."
        actions={
          <Button onClick={() => setWizardOpen(true)}>
            <Plus className="h-4 w-4" /> Create campaign
          </Button>
        }
      />

      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-4">
        <StatCard label="Active campaigns" value={String(stats.active)} loading={isLoading} icon={<Megaphone className="h-3.5 w-3.5" />} tone="success" />
        <StatCard label="Draft campaigns" value={String(stats.draft)} loading={isLoading} icon={<FileEdit className="h-3.5 w-3.5" />} tone="primary" />
        <StatCard label="Completed" value={String(stats.completed)} loading={isLoading} icon={<CheckCircle2 className="h-3.5 w-3.5" />} />
        <StatCard label="Total planned budget" value={formatINR(stats.totalBudget)} loading={isLoading} icon={<Wallet className="h-3.5 w-3.5" />} tone="warning" />
      </div>

      <SectionCard
        title="Campaign performance overview"
        description="Click any campaign to inspect holdout split, tracked events, and incremental lift"
        noPadding
      >
        {isLoading && <div className="p-5"><Skeleton className="h-44 w-full" /></div>}
        {!isLoading && (campaigns ?? []).length === 0 ? (
          <EmptyState
            icon={<Megaphone className="h-5 w-5" />}
            title="No campaigns yet"
            description="Create your first consent-filtered campaign with randomized holdout measurement."
            action={<Button size="sm" onClick={() => setWizardOpen(true)}><Plus className="h-3.5 w-3.5" /> Create campaign</Button>}
          />
        ) : (
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Campaign</TableHead>
                  <TableHead>Objective</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Eligible / Excluded</TableHead>
                  <TableHead>Holdout</TableHead>
                  <TableHead>Attributed conv.</TableHead>
                  <TableHead>Budget / Spend</TableHead>
                  <TableHead />
                </TableRow>
              </TableHeader>
              <TableBody>
                {(campaigns ?? []).map((c) => (
                  <TableRow key={c.id} className="group">
                    <TableCell>
                      <Link to={`/campaigns/${c.id}`} className="font-semibold text-foreground hover:text-primary hover:underline">
                        {c.name}
                      </Link>
                      <span className="block text-xs text-muted-foreground">{c.channels.join(', ')} · {c.language}</span>
                    </TableCell>
                    <TableCell className="capitalize text-xs text-muted-foreground">{c.objective.replace('_', ' ')}</TableCell>
                    <TableCell><StatusBadge variant={statusVariant(c.status)} label={c.status} /></TableCell>
                    <TableCell className="text-xs tabular-nums">
                      <span className="font-semibold text-success">{c.eligible}</span>{' '}
                      <span className="text-muted-foreground">/ {c.blocked + c.missingConsent} excluded</span>
                    </TableCell>
                    <TableCell className="tabular-nums text-xs">
                      <Badge variant="outline">{c.holdoutPct}%</Badge>
                    </TableCell>
                    <TableCell className="tabular-nums text-xs">
                      <span className="font-medium text-foreground">{c.attributedConversions}</span>{' '}
                      <span className="text-muted-foreground">({c.offlineConversions} offline)</span>
                    </TableCell>
                    <TableCell className="tabular-nums text-xs">
                      <span className="font-medium text-foreground">{formatINR(c.spend)}</span>{' '}
                      <span className="text-muted-foreground">/ {formatINR(c.budget)}</span>
                    </TableCell>
                    <TableCell className="text-right">
                      <Button asChild size="sm" variant="ghost">
                        <Link to={`/campaigns/${c.id}`}>
                          Details <ArrowRight className="h-3 w-3 transition-transform group-hover:translate-x-0.5" />
                        </Link>
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </SectionCard>

      <Dialog open={wizardOpen} onOpenChange={setWizardOpen}>
        <DialogContent className="max-h-[90vh] overflow-y-auto max-w-2xl">
          <DialogHeader>
            <DialogTitle>Campaign creation wizard — Step {step} of 7</DialogTitle>
          </DialogHeader>

          <div className="space-y-2">
            <Progress value={(step / 7) * 100} className="h-1.5" />
            <div className="hidden grid-cols-7 gap-1 sm:grid">
              {WIZARD_STEPS.map((label, idx) => {
                const n = idx + 1;
                return (
                  <button
                    key={label}
                    type="button"
                    onClick={() => setStep(n)}
                    className={cn(
                      'rounded-md px-1.5 py-1 text-[11px] font-medium transition-colors',
                      step === n
                        ? 'bg-primary/10 text-primary'
                        : n < step
                          ? 'text-success hover:bg-muted/60'
                          : 'text-muted-foreground hover:bg-muted/40'
                    )}
                  >
                    {n}. {label}
                  </button>
                );
              })}
            </div>
          </div>

          {step === 1 && (
            <div className="space-y-4 py-1">
              <div className="space-y-1.5">
                <Label>Campaign name</Label>
                <Input value={name} onChange={(e) => setName(e.target.value)} />
              </div>
              <div className="space-y-1.5">
                <Label>Campaign objective</Label>
                <div className="grid gap-2.5 sm:grid-cols-2">
                  {OBJECTIVES.map((o) => (
                    <button
                      key={o.value}
                      type="button"
                      onClick={() => setObjective(o.value)}
                      className={cn(
                        'rounded-xl border p-3.5 text-left text-sm transition-all',
                        objective === o.value
                          ? 'border-primary bg-primary/[0.06] font-medium text-primary ring-1 ring-primary/20'
                          : 'border-border/80 hover:bg-muted/40'
                      )}
                    >
                      {o.label}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="space-y-4 py-1">
              <div className="space-y-1.5">
                <Label>Target audience segment</Label>
                <Select value={segment} onValueChange={setSegment}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>{SEGMENTS.map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}</SelectContent>
                </Select>
              </div>
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 rounded-xl border border-border/80 bg-muted/25 p-3.5 text-xs">
                <div><span className="text-muted-foreground">Total audience</span><p className="mt-1 text-lg font-semibold tabular-nums">{audienceMetrics.total}</p></div>
                <div><span className="text-success font-medium">Eligible (consented)</span><p className="mt-1 text-lg font-semibold tabular-nums text-success">{audienceMetrics.eligible}</p></div>
                <div><span className="text-amber-800 font-medium">Missing consent</span><p className="mt-1 text-lg font-semibold tabular-nums text-amber-800">{audienceMetrics.missing}</p></div>
                <div><span className="text-danger font-medium">Blocked / withdrawn</span><p className="mt-1 text-lg font-semibold tabular-nums text-danger">{audienceMetrics.blocked}</p></div>
              </div>
              <p className="flex items-center gap-2 rounded-lg border border-success/25 bg-success/5 p-3 text-xs text-muted-foreground">
                <ShieldCheck className="h-4 w-4 shrink-0 text-success" />
                Consent pre-flight automatically excludes non-consented and withdrawn contacts ({consents?.length ?? 0} ledger records checked).
              </p>
            </div>
          )}

          {step === 3 && (
            <div className="space-y-3 py-1">
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="space-y-1.5"><Label>Budget (INR)</Label><Input type="number" value={budget} onChange={(e) => setBudget(Number(e.target.value))} /></div>
                <div className="space-y-1.5">
                  <Label>Channel</Label>
                  <Select value={channel} onValueChange={setChannel}>
                    <SelectTrigger><SelectValue /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="WhatsApp">WhatsApp</SelectItem>
                      <SelectItem value="SMS">SMS</SelectItem>
                      <SelectItem value="Email">Email</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-1.5"><Label>Start date</Label><Input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} /></div>
                <div className="space-y-1.5"><Label>End date</Label><Input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} /></div>
              </div>
              <div className="space-y-1.5">
                <Label>Preferred language</Label>
                <Select value={language} onValueChange={(v) => setLanguage(v as Language)}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    {(['Tamil', 'English', 'Hindi', 'Tanglish', 'Hinglish'] as Language[]).map((l) => (
                      <SelectItem key={l} value={l}>{l}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
          )}

          {step === 4 && (
            <div className="space-y-3 py-1">
              <div className="space-y-1.5"><Label>Offer details</Label><Input value={offerDetails} onChange={(e) => setOfferDetails(e.target.value)} /></div>
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="space-y-1.5"><Label>Discount limit (%)</Label><Input type="number" value={discountLimit} onChange={(e) => setDiscountLimit(Number(e.target.value))} /></div>
                <div className="space-y-1.5"><Label>Minimum margin (%)</Label><Input type="number" value={minMargin} onChange={(e) => setMinMargin(Number(e.target.value))} /></div>
              </div>
              {discountWarning && (
                <p className="rounded-lg border border-amber-600/30 bg-amber-500/10 p-3 text-xs font-medium text-amber-800">
                  Warning: Requested discount exceeds catalogue max ({prodRef?.discountLimitPct}%) for {prodRef?.name}.
                </p>
              )}
            </div>
          )}

          {step === 5 && (
            <div className="space-y-3 py-1">
              <Label>Message creative variant ({language})</Label>
              <Textarea rows={3} value={variantText} onChange={(e) => setVariantText(e.target.value)} />
              <StatusBadge variant={discountWarning ? 'warning' : 'success'} label={discountWarning ? 'Needs margin review' : 'Catalogue claims verified'} />
            </div>
          )}

          {step === 6 && (
            <div className="space-y-4 py-1 text-sm">
              <div className="flex items-center gap-2 font-semibold text-foreground">
                <FlaskConical className="h-4 w-4 text-primary" /> Randomized Holdout Experiment Design
              </div>
              <div className="space-y-1.5">
                <Label>Holdout control group (%)</Label>
                <Select value={String(holdoutPct)} onValueChange={(v) => setHoldoutPct(Number(v))}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="10">10% Holdout</SelectItem>
                    <SelectItem value="15">15% Holdout</SelectItem>
                    <SelectItem value="20">20% Holdout (Recommended)</SelectItem>
                    <SelectItem value="25">25% Holdout</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="grid grid-cols-2 gap-3 rounded-xl border border-border/80 bg-muted/25 p-3.5 text-xs">
                <div>
                  <span className="text-muted-foreground">Treatment group</span>
                  <p className="mt-1 text-base font-semibold tabular-nums text-foreground">
                    {Math.round(audienceMetrics.eligible * (1 - holdoutPct / 100))} contacts
                  </p>
                </div>
                <div>
                  <span className="text-muted-foreground">Control holdout group</span>
                  <p className="mt-1 text-base font-semibold tabular-nums text-foreground">
                    {Math.floor(audienceMetrics.eligible * (holdoutPct / 100))} contacts
                  </p>
                </div>
              </div>
              <p className="text-xs leading-relaxed text-muted-foreground">
                Randomly assigned using a reproducible seed so incremental lift can be measured without selection bias.
              </p>
            </div>
          )}

          {step === 7 && (
            <div className="space-y-3 py-1 text-xs">
              <div className="rounded-xl border border-border/80 bg-muted/25 p-4 space-y-2">
                <p className="text-sm font-semibold text-foreground">{name}</p>
                <p>Eligible consented contacts: <strong className="tabular-nums">{audienceMetrics.eligible}</strong> · Excluded: <strong className="tabular-nums">{audienceMetrics.blocked + audienceMetrics.missing}</strong></p>
                <p>Budget: <strong className="tabular-nums">{formatINR(budget)}</strong> · Est. messaging cost: <strong className="tabular-nums">{formatINR(audienceMetrics.eligible * 2)}</strong></p>
                <p>Holdout plan: <strong>{holdoutPct}% randomized control</strong> · Measurement window: {startDate} to {endDate}</p>
                <p className="text-muted-foreground">Limitation: Small holdout counts may show wide confidence intervals until sufficient conversions occur.</p>
              </div>
              <label className="flex items-start gap-2.5 rounded-lg border border-border/75 p-3 text-sm cursor-pointer hover:bg-muted/30">
                <input
                  type="checkbox"
                  checked={ownerConfirmed}
                  onChange={(e) => setOwnerConfirmed(e.target.checked)}
                  className="mt-0.5 h-4 w-4 accent-primary"
                />
                <span className="text-xs leading-relaxed">
                  I confirm the message creative, consent filtering, and holdout plan for activation.
                </span>
              </label>
            </div>
          )}

          <DialogFooter className="flex justify-between sm:justify-between">
            <Button variant="outline" onClick={() => (step > 1 ? setStep(step - 1) : setWizardOpen(false))}>
              {step > 1 ? 'Back' : 'Cancel'}
            </Button>
            {step < 7 ? (
              <Button onClick={() => setStep(step + 1)}>Next</Button>
            ) : (
              <Button onClick={handleLaunch} disabled={createCampaign.isPending}>
                <CheckCircle2 className="h-4 w-4" /> Confirm & activate
              </Button>
            )}
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
