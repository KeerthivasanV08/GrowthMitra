import { Link } from 'react-router-dom';
import { ArrowRight, CalendarClock, ShieldCheck, TrendingUp, Zap } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Skeleton } from '@/components/ui/skeleton';
import { ApiErrorAlert, StatCard } from '@/components/shared/PageParts';
import { useDashboardSummary, useLeads } from '@/hooks/useApi';
import { DATA_MODE } from '@/services/apiClient';
import { formatCurrency, formatNumber, timeAgo } from '@/lib/format';
import { cn } from '@/lib/utils';

const priorities = [
  { title: 'New enquiries are waiting for a response', why: 'First responses within an hour convert roughly twice as often.', badge: 'High priority', tone: 'destructive', cta: 'Open inbox', href: '/follow-ups' },
  { title: 'High-intent leads need owner attention', why: 'Hot leads requested pricing or bulk quotes recently.', badge: 'High priority', tone: 'destructive', cta: 'Review leads', href: '/leads?filter=hot' },
  { title: 'Weekend response time is slower than usual', why: 'Review follow-up schedules and consent coverage before weekend traffic.', badge: 'Watch', tone: 'secondary', cta: 'See analytics', href: '/analytics' },
];

export default function Dashboard() {
  const { data: leads, isLoading: leadsLoading, isError: leadsErr, error: leadsError, refetch: refetchLeads } = useLeads();
  const { data: summary, isLoading: sumLoading, isError: sumErr, error: sumError, refetch: refetchSum } = useDashboardSummary();

  const isLoading = leadsLoading || sumLoading;
  const kpis = summary?.kpis;
  const funnel = summary?.funnel ?? [];
  const leadTrend = summary?.leadTrend ?? [];
  const revenueTrend = summary?.revenueTrend ?? [];

  const activity = leads
    ?.slice()
    .sort((a, b) => new Date(b.lastInteractionAt).getTime() - new Date(a.lastInteractionAt).getTime())
    .slice(0, 5) ?? [];

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2">
          <h1 className="text-2xl font-semibold tracking-tight">Good morning</h1>
          <Badge variant={DATA_MODE === 'demo' ? 'secondary' : 'success'}>
            {DATA_MODE === 'demo' ? 'Demo workspace' : 'Connected to Backend API'}
          </Badge>
        </div>
        <p className="text-sm text-muted-foreground">Ananya Handicrafts · {new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' })}</p>
      </div>

      {(leadsErr || sumErr) && (
        <ApiErrorAlert error={leadsError || sumError} onRetry={() => { refetchLeads(); refetchSum(); }} />
      )}

      <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
        <StatCard label="Total leads" value={formatNumber(kpis?.totalLeads ?? 0)} loading={isLoading} />
        <StatCard label="New leads" value={formatNumber(kpis?.newLeads ?? 0)} loading={isLoading} />
        <StatCard label="Hot leads" value={formatNumber(kpis?.hotLeads ?? 0)} hint="High intent right now" loading={isLoading} />
        <StatCard label="Unanswered" value={formatNumber(kpis?.unanswered ?? 0)} hint="Waiting on first reply" loading={isLoading} />
        <StatCard label="Pending approvals" value={formatNumber(kpis?.pendingApprovals ?? 0)} hint="Follow-ups to review" loading={isLoading} />
        <StatCard label="Active campaigns" value={formatNumber(kpis?.activeCampaigns ?? 0)} loading={isLoading} />
      </div>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="flex items-center gap-2 text-base"><Zap className="h-4 w-4 text-amber-500" /> Your next best actions</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-3 md:grid-cols-3">
          {priorities.map((p) => (
            <div key={p.title} className="rounded-lg border p-4 flex flex-col gap-2">
              <Badge variant={p.tone as 'destructive' | 'secondary'} className="w-fit">{p.badge}</Badge>
              <p className="font-medium leading-snug">{p.title}</p>
              <p className="text-xs text-muted-foreground">{p.why}</p>
              <Button asChild variant="outline" size="sm" className="mt-auto w-fit">
                <Link to={p.href}>{p.cta} <ArrowRight className="ml-1 h-3 w-3" /></Link>
              </Button>
            </div>
          ))}
        </CardContent>
      </Card>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-base">Lead funnel</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            {sumLoading && <Skeleton className="h-32 w-full" />}
            {funnel.map((f, i) => (
              <div key={f.stage}>
                <div className="mb-1 flex justify-between text-xs">
                  <span className="font-medium">{f.stage}</span>
                  <span className="tabular-nums text-muted-foreground">{f.count}</span>
                </div>
                <Progress value={funnel[0]?.count ? (f.count / funnel[0].count) * 100 : 0} className="h-2" />
                {i < funnel.length - 1 && <div className="ml-2 h-2 border-l border-dashed" />}
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-base">Recent activity</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            {activity.map((l) => (
              <Link key={l.id} to={`/leads/${l.id}`} className="flex items-start gap-2 text-sm hover:underline">
                <span className={cn('mt-1 h-1.5 w-1.5 shrink-0 rounded-full', l.temperature === 'hot' ? 'bg-red-500' : 'bg-muted-foreground/40')} />
                <span>
                  <span className="font-medium">{l.name}</span> — {l.requirement.length > 44 ? l.requirement.slice(0, 44) + '…' : l.requirement}
                  <span className="block text-xs text-muted-foreground">{timeAgo(l.lastInteractionAt)}</span>
                </span>
              </Link>
            ))}
            {leadsLoading && <Skeleton className="h-24 w-full" />}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-base"><ShieldCheck className="h-4 w-4 text-success" /> Consent health</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-sm">
            <div>
              <div className="mb-1 flex justify-between text-xs"><span>Consent coverage</span><span className="tabular-nums font-medium">{kpis?.consentCoveragePct ?? 0}%</span></div>
              <Progress value={kpis?.consentCoveragePct ?? 0} className="h-2" />
            </div>
            <ul className="space-y-1.5 text-xs text-muted-foreground">
              <li className="flex items-center gap-2"><ShieldCheck className="h-3.5 w-3.5 text-success" /> {kpis?.consentGrantedCount ?? 0} contacts with valid marketing consent</li>
              <li className="flex items-center gap-2"><ShieldCheck className="h-3.5 w-3.5 text-red-500" /> {kpis?.withdrawnCount ?? 0} contact(s) with withdrawn consent — suppressed</li>
              <li className="flex items-center gap-2"><CalendarClock className="h-3.5 w-3.5 text-info" /> Quiet hours 21:00–08:00 IST enforced</li>
            </ul>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-base"><TrendingUp className="h-4 w-4 text-primary" /> Leads captured per week</CardTitle>
          </CardHeader>
          <CardContent>
            <MiniBarChart data={leadTrend.map((d) => ({ label: d.label, value: d.leads }))} colorClass="bg-primary" />
            <p className="mt-2 text-xs text-muted-foreground">
              {DATA_MODE === 'demo' ? 'Demo data — connect Python backend for live persisted metrics.' : 'Calculated from persisted database lead records.'}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-base"><TrendingUp className="h-4 w-4 text-success" /> Revenue trend (₹)</CardTitle>
          </CardHeader>
          <CardContent>
            <MiniBarChart data={revenueTrend.map((d) => ({ label: d.label, value: d.revenue }))} colorClass="bg-success" />
            <p className="mt-2 text-sm text-muted-foreground">
              Recorded total: <span className="font-medium text-foreground">{formatCurrency(kpis?.monthRevenue ?? 0)}</span>
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function MiniBarChart({ data, colorClass }: { data: { label: string; value: number }[]; colorClass: string }) {
  const max = Math.max(...data.map((d) => d.value), 1);
  return (
    <div className="flex h-28 items-end gap-2" role="img" aria-label="Bar chart">
      {data.map((d) => (
        <div key={d.label} className="flex flex-1 flex-col items-center gap-1">
          <div className={cn('w-full rounded-t', colorClass)} style={{ height: `${Math.max(4, (d.value / max) * 96)}px` }} title={`${d.label}: ${d.value}`} />
          <span className="text-[10px] text-muted-foreground">{d.label}</span>
        </div>
      ))}
    </div>
  );
}
