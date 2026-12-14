import { Link } from 'react-router-dom';
import {
  ArrowRight,
  CalendarClock,
  CheckSquare,
  Clock,
  Flame,
  Megaphone,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Users,
  Zap,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Skeleton } from '@/components/ui/skeleton';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { ApiErrorAlert, EmptyState, SectionCard, StatCard } from '@/components/shared/PageParts';
import { useDashboardSummary, useLeads } from '@/hooks/useApi';
import { formatCurrency, formatNumber, initials, timeAgo } from '@/lib/format';
import { cn } from '@/lib/utils';
import { useApp } from '@/context/AppContext';

const priorities = [
  {
    title: 'New enquiries are waiting for a response',
    why: 'First responses within an hour convert roughly twice as often.',
    badge: 'High priority',
    tone: 'destructive' as const,
    cta: 'Open inbox',
    href: '/follow-ups',
  },
  {
    title: 'High-intent leads need owner attention',
    why: 'Hot leads requested pricing or bulk quotes recently.',
    badge: 'High priority',
    tone: 'destructive' as const,
    cta: 'Review leads',
    href: '/leads?filter=hot',
  },
  {
    title: 'Weekend response time is slower than usual',
    why: 'Review follow-up schedules and consent coverage before weekend traffic.',
    badge: 'Watch',
    tone: 'secondary' as const,
    cta: 'See analytics',
    href: '/analytics',
  },
];

function getGreeting(): string {
  const hr = new Date().getHours();
  if (hr < 12) return 'Good morning';
  if (hr < 17) return 'Good afternoon';
  return 'Good evening';
}

export default function Dashboard() {
  const { lang } = useApp();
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

  const locale = lang === 'ta' ? 'ta-IN' : lang === 'hi' ? 'hi-IN' : 'en-IN';
  const todayFormatted = new Date().toLocaleDateString(locale, {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
  });

  return (
    <div className="space-y-6">
      <section className="dashboard-hero relative overflow-hidden rounded-2xl border border-primary/20 px-5 py-6 sm:px-7 sm:py-7">
        <div className="pointer-events-none absolute -right-20 -top-28 h-64 w-64 rounded-full border border-white/10" />
        <div className="pointer-events-none absolute -right-8 -top-16 h-40 w-40 rounded-full border border-white/10" />
        <div className="pointer-events-none absolute bottom-0 right-[18%] h-28 w-28 rounded-full bg-amber-400/20 blur-2xl dark:bg-zinc-300/10" />
        <div className="relative flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="mb-3 flex items-center gap-2">
              <span className="h-2 w-2 rounded-full bg-amber-500 shadow-[0_0_0_4px_rgba(245,158,11,0.16)] dark:bg-zinc-300 dark:shadow-[0_0_0_4px_rgba(212,212,216,0.14)]" />
                  <span className="text-[11px] font-semibold uppercase tracking-[0.16em] text-amber-900/75 dark:text-zinc-300">Workspace overview</span>
            </div>
            <h1 className="text-3xl font-semibold tracking-[-0.035em] text-foreground sm:text-[38px]">
              {getGreeting()}, Lakshmi
            </h1>
            <p className="mt-2 text-sm text-foreground/70">
              Ananya Handicrafts · {todayFormatted}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Button asChild variant="outline" size="sm" className="border-primary/25 bg-white/35 text-foreground hover:bg-white/60 dark:bg-white/5 dark:text-foreground dark:hover:bg-white/10">
              <Link to="/follow-ups">Review follow-ups</Link>
            </Button>
            <Button asChild size="sm" className="bg-primary text-primary-foreground hover:bg-primary/90">
              <Link to="/leads">View all leads <ArrowRight className="h-3.5 w-3.5" /></Link>
            </Button>
          </div>
        </div>
      </section>

      {(leadsErr || sumErr) && (
        <ApiErrorAlert error={leadsError || sumError} onRetry={() => { refetchLeads(); refetchSum(); }} />
      )}

      <div className="grid grid-cols-2 gap-3.5 md:grid-cols-3 xl:grid-cols-6">
        <StatCard
          label="Total leads"
          value={formatNumber(kpis?.totalLeads ?? 0)}
          loading={isLoading}
          icon={<Users className="h-3.5 w-3.5" />}
          tone="primary"
        />
        <StatCard
          label="New leads"
          value={formatNumber(kpis?.newLeads ?? 0)}
          loading={isLoading}
          icon={<Sparkles className="h-3.5 w-3.5" />}
          tone="primary"
        />
        <StatCard
          label="Hot leads"
          value={formatNumber(kpis?.hotLeads ?? 0)}
          hint="High intent right now"
          loading={isLoading}
          icon={<Flame className="h-3.5 w-3.5" />}
          tone="danger"
        />
        <StatCard
          label="Unanswered"
          value={formatNumber(kpis?.unanswered ?? 0)}
          hint="Waiting on first reply"
          loading={isLoading}
          icon={<Clock className="h-3.5 w-3.5" />}
          tone="warning"
        />
        <StatCard
          label="Pending approvals"
          value={formatNumber(kpis?.pendingApprovals ?? 0)}
          hint="Follow-ups to review"
          loading={isLoading}
          icon={<CheckSquare className="h-3.5 w-3.5" />}
          tone="warning"
        />
        <StatCard
          label="Active campaigns"
          value={formatNumber(kpis?.activeCampaigns ?? 0)}
          loading={isLoading}
          icon={<Megaphone className="h-3.5 w-3.5" />}
          tone="success"
        />
      </div>

      <SectionCard
        title="Your next best actions"
        description="Prioritised recommendations based on recent enquiry response times and intent signals"
        actions={<Zap className="h-4 w-4 text-amber-600" aria-hidden />}
      >
        <div className="grid gap-3.5 md:grid-cols-3">
          {priorities.map((p) => (
            <div
              key={p.title}
              className="group flex flex-col gap-2.5 rounded-xl border border-border/80 bg-muted/25 p-4 transition-all duration-150 hover:border-border hover:bg-card hover:shadow-card"
            >
              <Badge variant={p.tone} className="w-fit">{p.badge}</Badge>
              <p className="text-sm font-semibold leading-snug text-foreground">{p.title}</p>
              <p className="text-xs leading-relaxed text-muted-foreground">{p.why}</p>
              <Button asChild variant="outline" size="sm" className="mt-auto w-fit group-hover:border-primary/40">
                <Link to={p.href}>
                  {p.cta}
                  <ArrowRight className="h-3 w-3 transition-transform group-hover:translate-x-0.5" />
                </Link>
              </Button>
            </div>
          ))}
        </div>
      </SectionCard>

      <div className="grid gap-4 lg:grid-cols-3">
        <SectionCard title="Lead funnel" description="Stage-by-stage progression">
          <div className="space-y-3.5">
            {sumLoading && <Skeleton className="h-36 w-full" />}
            {!sumLoading && funnel.length === 0 && (
              <EmptyState title="No funnel data yet" description="Leads will populate funnel stages automatically." />
            )}
            {funnel.map((f, i) => {
              const base = funnel[0]?.count || 1;
              const pct = Math.round((f.count / base) * 100);
              return (
                <div key={f.stage}>
                  <div className="mb-1.5 flex items-center justify-between text-xs">
                    <span className="font-medium text-foreground">{f.stage}</span>
                    <span className="tabular-nums text-muted-foreground">
                      <strong className="font-semibold text-foreground">{f.count}</strong> · {pct}%
                    </span>
                  </div>
                  <Progress value={pct} className="h-2" />
                  {i < funnel.length - 1 && <div className="ml-2 h-2 border-l border-dashed border-border" />}
                </div>
              );
            })}
          </div>
        </SectionCard>

        <SectionCard
          title="Recent activity"
          description="Latest customer interactions"
          actions={<Link to="/leads" className="text-xs font-medium text-primary hover:underline">View all</Link>}
        >
          {leadsLoading ? (
            <div className="space-y-2.5">
              {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-11 w-full" />)}
            </div>
          ) : activity.length === 0 ? (
            <EmptyState title="No recent activity" description="New enquiries and replies appear here." />
          ) : (
            <div className="space-y-1.5">
              {activity.map((l) => (
                <Link
                  key={l.id}
                  to={`/leads/${l.id}`}
                  className="group flex items-start gap-3 rounded-lg p-2 transition-colors hover:bg-muted/60"
                >
                  <Avatar className="mt-0.5 h-7 w-7 shrink-0">
                    <AvatarFallback className="bg-secondary text-[10px] font-semibold text-secondary-foreground">
                      {initials(l.name)}
                    </AvatarFallback>
                  </Avatar>
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between gap-2">
                      <p className="truncate text-sm font-medium text-foreground group-hover:text-primary">{l.name}</p>
                      <span className="shrink-0 text-[11px] tabular-nums text-muted-foreground">
                        {timeAgo(l.lastInteractionAt)}
                      </span>
                    </div>
                    <p className="truncate text-xs text-muted-foreground">{l.requirement}</p>
                  </div>
                  <span
                    className={cn(
                      'mt-2 h-2 w-2 shrink-0 rounded-full',
                      l.temperature === 'hot' ? 'bg-danger' : l.temperature === 'warm' ? 'bg-amber-500' : 'bg-muted-foreground/35'
                    )}
                    title={`${l.temperature} lead`}
                  />
                </Link>
              ))}
            </div>
          )}
        </SectionCard>

        <SectionCard
          title="Consent health"
          description="DPDP guardrails & quiet hours"
          actions={<Link to="/compliance" className="text-xs font-medium text-primary hover:underline">Consent ledger</Link>}
        >
          <div className="space-y-4 text-sm">
            <div className="rounded-lg border border-border/80 bg-muted/30 p-3">
              <div className="mb-1.5 flex items-center justify-between text-xs">
                <span className="font-medium text-foreground">Marketing consent coverage</span>
                <span className="tabular-nums font-semibold text-primary">{kpis?.consentCoveragePct ?? 0}%</span>
              </div>
              <Progress value={kpis?.consentCoveragePct ?? 0} className="h-2" />
            </div>
            <ul className="space-y-2.5 text-xs text-muted-foreground">
              <li className="flex items-center gap-2.5 rounded-lg border border-border/60 px-3 py-2">
                <ShieldCheck className="h-4 w-4 shrink-0 text-success" />
                <span><strong className="font-semibold text-foreground tabular-nums">{kpis?.consentGrantedCount ?? 0}</strong> contacts with valid marketing consent</span>
              </li>
              <li className="flex items-center gap-2.5 rounded-lg border border-border/60 px-3 py-2">
                <ShieldAlert className="h-4 w-4 shrink-0 text-danger" />
                <span><strong className="font-semibold text-foreground tabular-nums">{kpis?.withdrawnCount ?? 0}</strong> contact(s) with withdrawn consent — suppressed</span>
              </li>
              <li className="flex items-center gap-2.5 rounded-lg border border-border/60 px-3 py-2">
                <CalendarClock className="h-4 w-4 shrink-0 text-info" />
                <span>Quiet hours <strong className="font-semibold text-foreground">21:00–08:00 IST</strong> enforced</span>
              </li>
            </ul>
          </div>
        </SectionCard>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <SectionCard
          title="Leads captured per week"
          description="Calculated from persisted workspace lead records."
          actions={<TrendingUp className="h-4 w-4 text-primary" aria-hidden />}
        >
          <div className="h-44 w-full" role="img" aria-label="Leads captured per week bar chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={leadTrend} margin={{ top: 6, right: 8, left: -24, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" vertical={false} />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }} axisLine={false} tickLine={false} />
                <Tooltip
                  cursor={{ fill: 'hsl(var(--muted) / 0.5)' }}
                  contentStyle={{
                    backgroundColor: 'hsl(var(--card))',
                    border: '1px solid hsl(var(--border))',
                    borderRadius: '8px',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="leads" name="Leads" fill="hsl(var(--primary))" radius={[6, 6, 0, 0]} maxBarSize={36} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </SectionCard>

        <SectionCard
          title="Revenue trend (₹)"
          description="Confirmed sales across recent periods"
          actions={
            <span className="text-xs text-muted-foreground">
              Total: <strong className="font-semibold tabular-nums text-foreground">{formatCurrency(kpis?.monthRevenue ?? 0)}</strong>
            </span>
          }
        >
          <div className="h-44 w-full" role="img" aria-label="Revenue trend bar chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={revenueTrend} margin={{ top: 6, right: 8, left: -8, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" vertical={false} />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }} axisLine={false} tickLine={false} />
                <YAxis
                  tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
                  axisLine={false}
                  tickLine={false}
                  tickFormatter={(v: number) => (v >= 1000 ? `₹${Math.round(v / 1000)}k` : `₹${v}`)}
                />
                <Tooltip
                  cursor={{ fill: 'hsl(var(--muted) / 0.5)' }}
                  formatter={(v: number) => [formatCurrency(v), 'Revenue']}
                  contentStyle={{
                    backgroundColor: 'hsl(var(--card))',
                    border: '1px solid hsl(var(--border))',
                    borderRadius: '8px',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="revenue" name="Revenue" fill="hsl(var(--success))" radius={[6, 6, 0, 0]} maxBarSize={36} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </SectionCard>
      </div>
    </div>
  );
}
