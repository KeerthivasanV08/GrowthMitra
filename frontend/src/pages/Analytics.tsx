import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts';
import { ArrowRight, FlaskConical, Info, Plus, ShieldCheck, Store } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Progress } from '@/components/ui/progress';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { ApiErrorAlert, PageHeader, SectionCard, StatCard } from '@/components/shared/PageParts';
import { useAnalyticsOverview, useCampaigns, useLeads, useRecordSale } from '@/hooks/useApi';
import { demoRevenueTrend } from '@/data/demoData';
import { formatINR } from '@/lib/format';
import { toast } from '@/hooks/use-toast';
import type { Sale } from '@/types';

const ATTR_LABELS: Record<string, string> = {
  coupon_code: 'Coupon codes',
  click_to_chat: 'Click-to-chat WhatsApp links',
  tracked_number: 'Tracked phone numbers',
  upi_ref: 'UPI / payment ref hashes',
  owner_confirmed: 'Owner-confirmed in-store sales',
};

export default function Analytics() {
  const [daysWindow, setDaysWindow] = useState<string>('all');
  const daysNum = daysWindow === 'all' ? undefined : Number(daysWindow);

  const { data: overview, isLoading, isError, error, refetch } = useAnalyticsOverview(daysNum);
  const { data: leads } = useLeads();
  const { data: campaigns } = useCampaigns();
  const recordSale = useRecordSale();

  const [selectedCampaignId, setSelectedCampaignId] = useState<string>('cmp-1');
  const [saleOpen, setSaleOpen] = useState(false);
  const [saleLeadId, setSaleLeadId] = useState('lead-1');
  const [saleAmount, setSaleAmount] = useState(12500);
  const [saleMethod, setSaleMethod] = useState<Sale['attributionMethod']>('owner_confirmed');

  const kpis = overview?.kpis;
  const funnel = overview?.funnel ?? [];
  const sales = useMemo(() => overview?.sales ?? [], [overview?.sales]);
  const contentSummary = overview?.contentSummary;
  const complianceSummary = overview?.complianceSummary;

  const selectedCamp = useMemo(
    () => (campaigns ?? []).find((c) => c.id === selectedCampaignId) ?? campaigns?.[0],
    [campaigns, selectedCampaignId]
  );

  const offlineAttribution = useMemo(() => {
    const counts: Record<string, { count: number; amount: number }> = {};
    for (const s of sales) {
      if (!counts[s.attributionMethod]) counts[s.attributionMethod] = { count: 0, amount: 0 };
      counts[s.attributionMethod].count += 1;
      counts[s.attributionMethod].amount += s.amount;
    }
    return Object.entries(counts);
  }, [sales]);

  const campaignChartData = useMemo(
    () =>
      (campaigns ?? []).map((c) => ({
        name: c.name.length > 18 ? c.name.slice(0, 18) + '…' : c.name,
        attributed: c.attributedConversions,
        offline: c.offlineConversions,
      })),
    [campaigns]
  );

  return (
    <div className="space-y-6">
      <PageHeader
        title="Business Analytics"
        description="Honest measurement separating observed attribution from randomized incremental lift."
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <Select value={daysWindow} onValueChange={setDaysWindow}>
              <SelectTrigger className="w-36 text-xs"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All time</SelectItem>
                <SelectItem value="7">Last 7 days</SelectItem>
                <SelectItem value="30">Last 30 days</SelectItem>
                <SelectItem value="90">Last 90 days</SelectItem>
              </SelectContent>
            </Select>
            <Button size="sm" onClick={() => setSaleOpen(true)}>
              <Plus className="mr-1.5 h-3.5 w-3.5" /> Record sale
            </Button>
          </div>
        }
      />
      {isError && <ApiErrorAlert error={error} onRetry={() => refetch()} />}

      <div className="grid grid-cols-2 gap-3 md:grid-cols-4 xl:grid-cols-7">
        <StatCard label="Total leads" value={String(kpis?.totalLeads ?? 0)} loading={isLoading} />
        <StatCard label="Qualified" value={String(kpis?.qualifiedLeads ?? 0)} loading={isLoading} />
        <StatCard label="Conversion rate" value={`${kpis?.conversionRatePct ?? 0}%`} loading={isLoading} />
        <StatCard label="Recorded sales" value={formatINR(kpis?.recordedSalesRevenue ?? 0)} loading={isLoading} />
        <StatCard label="Median 1st reply" value="2.4 hrs" hint="Weekends slower (9h)" />
        <StatCard label="Never contacted" value={String(kpis?.neverContacted ?? 0)} />
        <StatCard label="Campaign spend" value={formatINR(kpis?.campaignSpend ?? 0)} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <SectionCard title="Conversion funnel" description="Enquiry → First response → Qualified → Sale">
          <div className="space-y-3">
            {funnel.map((f) => (
              <div key={f.stage}>
                <div className="mb-1 flex justify-between text-xs">
                  <span className="font-medium">{f.stage}</span>
                  <span className="tabular-nums text-muted-foreground">{f.count}</span>
                </div>
                <Progress value={(f.count / Math.max(funnel[0].count, 1)) * 100} className="h-2.5" />
              </div>
            ))}
          </div>
        </SectionCard>

        <SectionCard title="Revenue trend (INR)" description="Monthly confirmed sales in demo workspace">
          <div className="h-48 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={demoRevenueTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5EBE7" />
                <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip formatter={(v: number) => formatINR(v)} />
                <Line type="monotone" dataKey="revenue" stroke="#176B50" strokeWidth={2.5} dot={{ r: 3 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </SectionCard>
      </div>

      <SectionCard
        title="Incremental impact (Causal measurement)"
        description="Randomized holdout lift vs ordinary attributed conversions"
        actions={
          <Select value={selectedCamp?.id ?? ''} onValueChange={setSelectedCampaignId}>
            <SelectTrigger className="w-60 text-xs"><SelectValue placeholder="Select campaign" /></SelectTrigger>
            <SelectContent>
              {(campaigns ?? []).map((c) => <SelectItem key={c.id} value={c.id}>{c.name}</SelectItem>)}
            </SelectContent>
          </Select>
        }
      >
        {selectedCamp && (
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="space-y-2 text-sm">
              <div className="flex items-center gap-2 font-medium">
                <FlaskConical className="h-4 w-4 text-primary" />
                <span>Measurement status: </span>
                <Badge variant={selectedCamp.measurementStatus === 'sufficient' ? 'success' : 'warning'}>
                  {selectedCamp.measurementStatus === 'sufficient' ? 'Sufficient evidence' : 'Insufficient evidence'}
                </Badge>
              </div>
              <p className="text-xs text-muted-foreground">
                Treatment conversions: <strong className="text-foreground">{selectedCamp.treatmentConversions}</strong> ({Math.round(selectedCamp.eligible * (1 - selectedCamp.holdoutPct / 100))} contacts)
              </p>
              <p className="text-xs text-muted-foreground">
                Holdout conversions: <strong className="text-foreground">{selectedCamp.holdoutConversions}</strong> ({Math.floor(selectedCamp.eligible * (selectedCamp.holdoutPct / 100))} contacts)
              </p>
            </div>

            <div className="rounded-lg border p-3 text-sm">
              {selectedCamp.measurementStatus === 'sufficient' && selectedCamp.liftEstimatePct !== null && selectedCamp.liftCI ? (
                <>
                  <p className="text-xs text-muted-foreground">Estimated incremental lift</p>
                  <p className="text-2xl font-semibold text-success">+{selectedCamp.liftEstimatePct}%</p>
                  <p className="text-xs text-muted-foreground">95% CI: [{selectedCamp.liftCI[0]}%, {selectedCamp.liftCI[1]}%] · Holdout {selectedCamp.holdoutPct}%</p>
                </>
              ) : (
                <div className="flex gap-2 text-xs text-foreground">
                  <Info className="h-4 w-4 shrink-0 text-warning" />
                  <span>Not enough evidence yet to estimate reliable incremental lift. Do not assume attributed clicks equal causal sales.</span>
                </div>
              )}
            </div>

            <div className="rounded-lg bg-muted/50 p-3 text-xs text-muted-foreground space-y-1">
              <p className="font-medium text-foreground">Attributed vs Incremental</p>
              <p><strong>Attributed results ({selectedCamp.attributedConversions}):</strong> Leads who clicked a link or redeemed a coupon — some may have bought anyway.</p>
              <p><strong>Incremental results:</strong> Additional conversions above the randomized holdout group.</p>
            </div>
          </div>
        )}
      </SectionCard>

      <div className="grid gap-6 lg:grid-cols-2">
        <SectionCard title="Campaign comparison" description="Attributed & offline conversions by campaign">
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={campaignChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5EBE7" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="attributed" name="Total attributed" fill="#176B50" radius={[4, 4, 0, 0]} />
                <Bar dataKey="offline" name="Offline conversions" fill="#DDAA55" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </SectionCard>

        <SectionCard title="Offline-to-online attribution" description="Tracked sales across digital & in-store methods">
          <div className="space-y-2.5 text-sm">
            {offlineAttribution.map(([method, data]) => (
              <div key={method} className="flex items-center justify-between rounded-lg border p-2.5 text-xs">
                <span className="flex items-center gap-2 font-medium">
                  <Store className="h-3.5 w-3.5 text-primary" />
                  {ATTR_LABELS[method] ?? method}
                </span>
                <span className="tabular-nums">
                  {data.count} sales · <strong>{formatINR(data.amount)}</strong>
                </span>
              </div>
            ))}
          </div>
        </SectionCard>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <SectionCard title="Content performance summary">
          <div className="grid grid-cols-2 gap-3 text-xs">
            <div className="rounded-lg border p-3"><span className="text-muted-foreground">Planned posts</span><p className="text-lg font-semibold">{contentSummary?.plannedPosts ?? 0}</p></div>
            <div className="rounded-lg border p-3"><span className="text-muted-foreground">Approved posts</span><p className="text-lg font-semibold">{contentSummary?.approvedPosts ?? 0}</p></div>
            <div className="rounded-lg border p-3"><span className="text-muted-foreground">Avg novelty score</span><p className="text-lg font-semibold">{contentSummary?.avgNoveltyScore ?? 0}/100</p></div>
            <div className="rounded-lg border p-3"><span className="text-muted-foreground">Claim warnings</span><p className="text-lg font-semibold text-warning">{contentSummary?.claimWarnings ?? 0}</p></div>
          </div>
        </SectionCard>

        <SectionCard title="Compliance analytics">
          <div className="space-y-3 text-xs">
            <div>
              <div className="mb-1 flex justify-between"><span>Consent coverage</span><span className="font-semibold">{complianceSummary?.consentCoveragePct ?? 0}%</span></div>
              <Progress value={complianceSummary?.consentCoveragePct ?? 0} className="h-2" />
            </div>
            <div className="grid grid-cols-3 gap-2">
              <div className="rounded-lg border p-2.5"><span className="text-muted-foreground">Withdrawn</span><p className="font-semibold text-danger">{complianceSummary?.withdrawnCount ?? 0}</p></div>
              <div className="rounded-lg border p-2.5"><span className="text-muted-foreground">Guard checks</span><p className="font-semibold text-warning">Enforced</p></div>
              <div className="rounded-lg border p-2.5 flex flex-col"><span className="text-muted-foreground">Guard status</span><span className="font-semibold text-success flex items-center gap-1"><ShieldCheck className="h-3.5 w-3.5" /> Active</span></div>
            </div>
          </div>
        </SectionCard>
      </div>

      <Dialog open={saleOpen} onOpenChange={setSaleOpen}>
        <DialogContent>
          <DialogHeader><DialogTitle>Record confirmed sale</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div className="space-y-1">
              <Label>Lead</Label>
              <Select value={saleLeadId} onValueChange={setSaleLeadId}>
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>{(leads ?? []).map((l) => <SelectItem key={l.id} value={l.id}>{l.name}</SelectItem>)}</SelectContent>
              </Select>
            </div>
            <div className="space-y-1"><Label>Amount (INR)</Label><Input type="number" value={saleAmount} onChange={(e) => setSaleAmount(Number(e.target.value))} /></div>
            <div className="space-y-1">
              <Label>Attribution method</Label>
              <Select value={saleMethod} onValueChange={(v) => setSaleMethod(v as Sale['attributionMethod'])}>
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  {Object.entries(ATTR_LABELS).map(([k, v]) => <SelectItem key={k} value={k}>{v}</SelectItem>)}
                </SelectContent>
              </Select>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setSaleOpen(false)}>Cancel</Button>
            <Button
              disabled={recordSale.isPending}
              onClick={() =>
                recordSale.mutate(
                  { leadId: saleLeadId, amount: saleAmount, attributionMethod: saleMethod },
                  {
                    onSuccess: () => { setSaleOpen(false); toast({ title: 'Sale recorded', description: `${formatINR(saleAmount)} attributed via ${ATTR_LABELS[saleMethod]}.` }); },
                    onError: (e) => toast({ title: 'Error recording sale', description: e.message, variant: 'destructive' }),
                  }
                )
              }
            >Save sale</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <SectionCard title="Recommended actions">
        <div className="grid gap-3 md:grid-cols-3">
          {[
            { title: 'Improve weekend response coverage', why: 'Median weekend reply time is 9h vs 2h on weekdays.', cta: 'Open Follow-ups', to: '/follow-ups' },
            { title: 'Scale Pongal Gift Hampers campaign', why: 'Only active campaign with sufficient positive incremental lift (+41%).', cta: 'View Campaign', to: '/campaigns/cmp-1' },
            { title: 'Refresh repeated offer captions', why: 'Offer posts showed lower novelty (55/100) than craft stories (78/100).', cta: 'Open Content Studio', to: '/content' },
          ].map((rec) => (
            <div key={rec.title} className="rounded-lg border p-4 flex flex-col gap-2">
              <p className="text-sm font-medium">{rec.title}</p>
              <p className="text-xs text-muted-foreground">{rec.why}</p>
              <Button asChild size="sm" variant="outline" className="mt-auto w-fit">
                <Link to={rec.to}>{rec.cta} <ArrowRight className="ml-1 h-3 w-3" /></Link>
              </Button>
            </div>
          ))}
        </div>
      </SectionCard>
    </div>
  );
}
