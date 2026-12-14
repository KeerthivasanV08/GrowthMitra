import { useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { Progress } from '@/components/ui/progress';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { PageHeader, SectionCard, StatCard, ApiErrorAlert, EmptyState } from '@/components/shared/PageParts';
import { ScoreBar, StatusBadge, temperatureVariant } from '@/components/shared/StatusBadge';
import { useAccountGraph, useFairness, useLeadReasons, useLeads, useScoreLead, useUpdateLead } from '@/hooks/useApi';
import { timeSince } from '@/lib/format';
import { cn } from '@/lib/utils';
import { BrainCircuit, Flame, Gauge, HelpCircle, Info, RefreshCw, Scale, Users } from 'lucide-react';
import { toast } from '@/hooks/use-toast';
import type { Lead } from '@/types';

const nodeColor: Record<string, string> = {
  household: 'bg-primary',
  organisation: 'bg-info',
  referral: 'bg-amber-500',
  lead: 'bg-success',
  enquiry: 'bg-muted-foreground',
};

export default function Intelligence() {
  const { data: leads, isLoading, isError, error, refetch } = useLeads();
  const [params] = useSearchParams();
  const preselected = params.get('lead');
  const [selectedId, setSelectedId] = useState<string | null>(preselected);

  const selected = useMemo(() => leads?.find((l) => l.id === selectedId) ?? null, [leads, selectedId]);
  const { data: reasons } = useLeadReasons(selected?.id);
  const scoreLead = useScoreLead();

  const dist = useMemo(() => {
    const rows = leads ?? [];
    const hot = rows.filter((l) => l.temperature === 'hot').length;
    const warm = rows.filter((l) => l.temperature === 'warm').length;
    const cold = rows.filter((l) => l.temperature === 'cold').length;
    const unclear = rows.filter((l) => l.temperature === 'unclear').length;
    const awaiting = rows.filter((l) => l.confidence < 50).length;
    return { hot, warm, cold, unclear, awaiting, total: rows.length };
  }, [leads]);

  const updateLead = useUpdateLead();
  const { data: graphData } = useAccountGraph();
  const { data: fairnessData } = useFairness();
  const edges = graphData?.edges ?? [];
  const groups = graphData?.groups ?? [];
  const fairness = fairnessData ?? [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Lead Intelligence"
        description="Fit, Intent and Confidence are shown separately — never merged into one unexplained number."
      />
      {isError && <ApiErrorAlert error={error} onRetry={() => refetch()} />}

      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-4">
        <StatCard
          label="Leads evaluated"
          value={String(dist.total)}
          loading={isLoading}
          icon={<Users className="h-3.5 w-3.5" />}
          tone="primary"
        />
        <StatCard
          label="Hot / Warm / Cold / Unclear"
          value={`${dist.hot} / ${dist.warm} / ${dist.cold} / ${dist.unclear}`}
          loading={isLoading}
          icon={<Flame className="h-3.5 w-3.5" />}
          tone="danger"
        />
        <StatCard
          label="Avg confidence"
          value={dist.total ? `${Math.round((leads ?? []).reduce((s, l) => s + l.confidence, 0) / dist.total)}/100` : '—'}
          loading={isLoading}
          icon={<Gauge className="h-3.5 w-3.5" />}
          tone="success"
        />
        <StatCard
          label="Awaiting clarification"
          value={String(dist.awaiting)}
          hint="Confidence below 50"
          loading={isLoading}
          icon={<HelpCircle className="h-3.5 w-3.5" />}
          tone="warning"
        />
      </div>

      <div className="grid gap-5 xl:grid-cols-5">
        <SectionCard
          className="xl:col-span-3"
          title="Lead intelligence table"
          description="Select a lead to see the full score explanation"
          noPadding
        >
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Lead</TableHead>
                  <TableHead>Fit</TableHead>
                  <TableHead>Intent</TableHead>
                  <TableHead>Confidence</TableHead>
                  <TableHead>Tier</TableHead>
                  <TableHead>Last activity</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {isLoading &&
                  Array.from({ length: 5 }).map((_, i) => (
                    <TableRow key={i}><TableCell colSpan={6}><Skeleton className="h-7 w-full" /></TableCell></TableRow>
                  ))}
                {(leads ?? []).map((l) => {
                  const isSel = selectedId === l.id;
                  return (
                    <TableRow
                      key={l.id}
                      data-state={isSel ? 'selected' : undefined}
                      className={cn(
                        'cursor-pointer',
                        isSel && 'bg-primary/[0.06] shadow-[inset_3px_0_0_0_hsl(var(--primary))]'
                      )}
                      onClick={() => setSelectedId(l.id)}
                    >
                      <TableCell>
                        <span className="font-medium text-foreground">{l.name}</span>
                        <span className="block text-xs text-muted-foreground">{l.language}</span>
                      </TableCell>
                      <TableCell className="w-24">
                        <span className="text-xs font-medium tabular-nums">{l.fitScore}</span>
                        <ScoreBar value={l.fitScore} className="mt-1" />
                      </TableCell>
                      <TableCell className="w-24">
                        <span className="text-xs font-medium tabular-nums">{l.intentScore}</span>
                        <ScoreBar value={l.intentScore} className="mt-1" />
                      </TableCell>
                      <TableCell className="w-24">
                        <span className="text-xs font-medium tabular-nums">{l.confidence}</span>
                        <ScoreBar value={l.confidence} className="mt-1" />
                      </TableCell>
                      <TableCell>
                        <StatusBadge variant={temperatureVariant(l.temperature)} label={l.temperature} withIcon={false} />
                      </TableCell>
                      <TableCell className="text-xs tabular-nums text-muted-foreground">
                        {timeSince(l.lastInteractionAt)}
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </div>
        </SectionCard>

        <SectionCard
          className="xl:col-span-2"
          title="Score details"
          description={selected ? `Explaining the assessment for ${selected.name}` : 'Select a lead from the table'}
        >
          {!selected || !reasons ? (
            <EmptyState
              icon={<BrainCircuit className="h-5 w-5" />}
              title="No lead selected yet"
              description="Choose a row from the intelligence table to inspect Fit, Intent, Confidence, and reason codes."
            />
          ) : (
            <div className="space-y-4 text-sm">
              <div className="rounded-xl border border-border/80 bg-muted/25 p-3">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-foreground">Fit</span>
                  <span className="tabular-nums font-semibold">{selected.fitScore}/100</span>
                </div>
                <ScoreBar value={selected.fitScore} className="my-1.5" />
                <p className="mb-2 text-xs text-muted-foreground">How suitable this lead is for your products and price range.</p>
                <ul className="list-disc space-y-1 pl-4 text-xs text-muted-foreground">
                  {reasons.fit.map((r, i) => <li key={i}>{r}</li>)}
                </ul>
              </div>

              <div className="rounded-xl border border-border/80 bg-muted/25 p-3">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-foreground">Intent</span>
                  <span className="tabular-nums font-semibold">{selected.intentScore}/100</span>
                </div>
                <ScoreBar value={selected.intentScore} className="my-1.5" />
                <p className="mb-2 text-xs text-muted-foreground">How strongly the lead is showing buying interest right now.</p>
                <ul className="list-disc space-y-1 pl-4 text-xs text-muted-foreground">
                  {reasons.intent.map((r, i) => <li key={i}>{r}</li>)}
                </ul>
              </div>

              <div className="rounded-xl border border-border/80 bg-muted/25 p-3">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-foreground">Confidence</span>
                  <span className="tabular-nums font-semibold">{selected.confidence}/100</span>
                </div>
                <ScoreBar value={selected.confidence} className="my-1.5" />
                <p className="mb-2 text-xs text-muted-foreground">How much reliable information supports the assessment.</p>
                <ul className="list-disc space-y-1 pl-4 text-xs text-muted-foreground">
                  {reasons.confidence.map((r, i) => <li key={i}>{r}</li>)}
                </ul>
              </div>

              <div>
                <p className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-muted-foreground">Top reason codes</p>
                <div className="space-y-1.5">
                  {reasons.top.map((t) => (
                    <div key={t.code} className="rounded-lg border border-border/80 bg-card p-2.5">
                      <code className="font-mono text-[11px] font-medium text-primary">{t.code}</code>
                      <p className="mt-0.5 text-xs text-muted-foreground">{t.explanation}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="flex items-start gap-2 rounded-lg border border-border/75 bg-muted/40 p-3 text-xs text-muted-foreground">
                <Info className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden />
                <span>
                  Limited-history priors applied: this business has {dist.total} leads on record, so the model borrows patterns from similar handicraft businesses until more history accumulates.
                </span>
              </div>

              <div className="flex flex-wrap gap-2 pt-1">
                <Button
                  variant="outline"
                  size="sm"
                  disabled={scoreLead.isPending}
                  onClick={() =>
                    scoreLead.mutate(selected.id, {
                      onSuccess: (res) =>
                        toast({
                          title: res.scoringStatus === 'model_unavailable' ? 'Model unavailable' : 'AI score refreshed',
                          description: `Model version: ${res.modelVersion} (${res.scoringStatus})`,
                        }),
                      onError: (err) => toast({ title: 'Scoring failed', description: err.message, variant: 'destructive' }),
                    })
                  }
                >
                  <RefreshCw className={`h-3.5 w-3.5 ${scoreLead.isPending ? 'animate-spin' : ''}`} /> Run AI score
                </Button>
                <Button variant="outline" size="sm" asChild>
                  <Link to={`/leads/${selected.id}`}>Open lead</Link>
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() =>
                    updateLead.mutate(
                      { id: selected.id, patch: { temperature: selected.temperature === 'hot' ? 'warm' : 'hot' } },
                      { onSuccess: () => toast({ title: 'Owner override applied', description: 'The tier was adjusted manually. The model notes this correction.' }) }
                    )
                  }
                >
                  Owner override
                </Button>
              </div>
            </div>
          )}
        </SectionCard>
      </div>

      <SectionCard
        title="Account graph"
        description="Consented relationships between leads, households, organisations and referral sources. Built only from first-party signals you collect — never private WhatsApp groups."
      >
        <div className="grid gap-4 lg:grid-cols-3">
          {groups.map((g) => (
            <div key={g.id} className="rounded-xl border border-border/80 bg-muted/20 p-4">
              <div className="mb-3 flex items-center gap-2">
                <span className={cn('h-2.5 w-2.5 rounded-full', nodeColor[g.type])} aria-hidden />
                <p className="text-sm font-semibold text-foreground">{g.name}</p>
                <Badge variant="outline" className="ml-auto text-[10px] capitalize">{g.type}</Badge>
              </div>
              <ul className="space-y-2">
                {g.members.map((mid) => {
                  const member: Lead | undefined = (leads ?? []).find((l) => l.id === mid);
                  const related = edges.filter((e) => e.from === g.id && e.to === mid);
                  return (
                    <li key={mid} className="rounded-lg border border-border/60 bg-card p-2.5 text-sm">
                      {member ? (
                        <Link to={`/leads/${mid}`} className="font-medium text-foreground hover:text-primary hover:underline">
                          {member.name}
                        </Link>
                      ) : (
                        <span className="font-medium">{mid}</span>
                      )}
                      {related.map((e, i) => (
                        <p key={i} className="mt-0.5 text-xs text-muted-foreground">
                          {e.relationship} · evidence: {e.evidenceConfidence}
                        </p>
                      ))}
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </div>
      </SectionCard>

      <SectionCard
        title="Fairness & model transparency"
        description="How the model is performing across languages, localities and sources. This is a small sample — it cannot prove fairness; the backend will monitor this continuously on live data."
      >
        <div className="grid gap-5 md:grid-cols-3">
          {['Language', 'Source', 'Locality'].map((dim) => (
            <div key={dim}>
              <p className="micro-label mb-2.5">By {dim.toLowerCase()}</p>
              <div className="space-y-2">
                {fairness.filter((f) => f.dimension === dim).map((f) => (
                  <div key={f.value} className="rounded-lg border border-border/80 bg-muted/20 p-3 text-sm">
                    <div className="flex justify-between">
                      <span className="font-medium text-foreground">{f.value}</span>
                      <span className="text-xs tabular-nums text-muted-foreground">{f.leads} leads</span>
                    </div>
                    <div className="mt-1 flex items-center gap-2 text-xs text-muted-foreground tabular-nums">
                      <span>avg confidence {f.avgConfidence}</span>
                      <span>· qualified {f.qualifiedPct}%</span>
                    </div>
                    <Progress value={f.qualifiedPct} className="mt-2 h-1.5" />
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
        <div className="mt-5 flex items-start gap-2.5 rounded-lg border border-border/75 bg-muted/40 p-3.5 text-xs leading-relaxed text-muted-foreground">
          <Scale className="mt-0.5 h-4 w-4 shrink-0 text-primary" aria-hidden />
          <span>
            Confidence limitation: leads with fewer than two interactions are scored with industry priors rather than business-specific history, which lowers confidence.
            Treatment-bias correction accounts for the fact that the business historically replied faster to some kinds of leads than others; controlled exploration tests recommendations fairly.
          </span>
        </div>
      </SectionCard>
    </div>
  );
}
