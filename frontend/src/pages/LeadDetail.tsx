import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { toast } from '@/hooks/use-toast';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { Textarea } from '@/components/ui/textarea';
import { Separator } from '@/components/ui/separator';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { SectionCard, ApiErrorAlert, EmptyState } from '@/components/shared/PageParts';
import { StatusBadge, consentVariant, temperatureVariant, statusVariant, ScoreBar } from '@/components/shared/StatusBadge';
import { useAccountGraph, useLead, useLeadInteractions, useLeadReasons, useScoreLead, useUpdateLead } from '@/hooks/useApi';
import { dataMode } from '@/services';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { formatDateTime, initials, timeSince } from '@/lib/format';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import {
  ArrowLeft,
  BrainCircuit,
  CheckCircle2,
  FileDown,
  Info,
  MapPin,
  Merge,
  MessageSquarePlus,
  Pencil,
  Phone,
  RefreshCw,
  ShieldCheck,
  Wallet,
  XCircle,
} from 'lucide-react';
import type { LeadStatus } from '@/types';

export default function LeadDetail() {
  const { leadId } = useParams<{ leadId: string }>();
  const { data: lead, isLoading, isError, error, refetch } = useLead(leadId);
  const { data: interactions } = useLeadInteractions(leadId);
  const { data: reasons } = useLeadReasons(leadId);
  const { data: graphData } = useAccountGraph();
  const scoreLead = useScoreLead();
  const updateLead = useUpdateLead();
  const [noteOpen, setNoteOpen] = useState(false);
  const [noteText, setNoteText] = useState('');
  const [scoreOpen, setScoreOpen] = useState(false);
  const [editOpen, setEditOpen] = useState(false);
  const [editReq, setEditReq] = useState('');
  const [editLoc, setEditLoc] = useState('');
  const [editBudget, setEditBudget] = useState('');

  if (isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-12 w-72" />
        <div className="grid gap-4 lg:grid-cols-3">
          <Skeleton className="h-64 lg:col-span-2" />
          <Skeleton className="h-64" />
        </div>
      </div>
    );
  }
  if (isError) {
    return <ApiErrorAlert error={error} onRetry={() => refetch()} />;
  }
  if (!lead) {
    return (
      <div className="card-surface py-12">
        <EmptyState
          title="Lead not found"
          description="This lead may have been removed or the URL is invalid."
          action={
            <Button variant="outline" asChild>
              <Link to="/leads"><ArrowLeft className="h-4 w-4" /> Back to leads</Link>
            </Button>
          }
        />
      </div>
    );
  }

  const edges = (graphData?.edges ?? []).filter((e) => e.to === lead.id || e.from === lead.id);

  const setStatus = (status: LeadStatus) => {
    updateLead.mutate(
      { id: lead.id, patch: { status } },
      { onSuccess: () => toast({ title: status === 'won' ? 'Lead marked as won' : status === 'lost' ? 'Lead marked as lost' : `Status updated to ${status}` }) }
    );
  };

  return (
    <div className="space-y-5">
      {/* Header Bar */}
      <div className="card-surface flex flex-wrap items-center gap-3 p-4">
        <Button variant="ghost" size="sm" asChild>
          <Link to="/leads"><ArrowLeft className="h-4 w-4" /> Leads</Link>
        </Button>
        <Separator orientation="vertical" className="hidden h-6 sm:block" />
        <Avatar className="h-10 w-10">
          <AvatarFallback className="bg-primary/10 text-xs font-semibold text-primary">
            {initials(lead.name)}
          </AvatarFallback>
        </Avatar>
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="truncate text-lg font-semibold text-foreground">{lead.name}</h1>
            <StatusBadge variant={temperatureVariant(lead.temperature)} label={lead.temperature} withIcon={false} />
            <StatusBadge variant={statusVariant(lead.status)} label={lead.status} withIcon={false} />
          </div>
          <p className="text-xs text-muted-foreground">Added {timeSince(lead.createdAt)} · Owner: {lead.owner}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              setEditReq(lead.requirement);
              setEditLoc(lead.location);
              setEditBudget(lead.budgetRange);
              setEditOpen(true);
            }}
          >
            <Pencil className="h-3.5 w-3.5" /> Edit
          </Button>
          <Button variant="outline" size="sm" onClick={() => setNoteOpen(true)}>
            <MessageSquarePlus className="h-3.5 w-3.5" /> Add note
          </Button>
          <Button size="sm" variant="secondary" onClick={() => setStatus('won')}>
            <CheckCircle2 className="h-3.5 w-3.5 text-success" /> Won
          </Button>
          <Button size="sm" variant="secondary" onClick={() => setStatus('lost')}>
            <XCircle className="h-3.5 w-3.5 text-danger" /> Lost
          </Button>
        </div>
      </div>

      <div className="grid gap-5 lg:grid-cols-3">
        <div className="space-y-5 lg:col-span-2">
          <SectionCard title="Profile & requirement">
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              <InfoRow icon={<Phone className="h-3.5 w-3.5 text-muted-foreground" />} label="Phone" value={lead.phone} />
              <InfoRow label="Source" value={lead.source} />
              <InfoRow icon={<MapPin className="h-3.5 w-3.5 text-muted-foreground" />} label="Location" value={lead.location} />
              <InfoRow label="Language" value={lead.language} />
              <InfoRow icon={<Wallet className="h-3.5 w-3.5 text-muted-foreground" />} label="Budget range" value={lead.budgetRange} />
              <InfoRow label="Status" value={<StatusBadge variant={statusVariant(lead.status)} label={lead.status} />} />
            </div>
            <div className="mt-4 rounded-xl border border-border/75 bg-muted/35 p-3.5">
              <p className="micro-label mb-1">Requirement</p>
              <p className="text-sm leading-relaxed text-foreground">{lead.requirement}</p>
            </div>
            {lead.notes && (
              <div className="mt-3 rounded-lg border border-amber-500/20 bg-amber-500/5 px-3.5 py-2.5 text-sm text-muted-foreground">
                <span className="font-medium text-foreground">Internal note: </span>{lead.notes}
              </div>
            )}
          </SectionCard>

          <SectionCard title="Activity timeline" description="Every interaction recorded for this lead">
            {(interactions ?? []).length === 0 ? (
              <EmptyState title="No interactions recorded yet" description="Messages, notes, and status changes will appear here." />
            ) : (
              <ol className="relative space-y-4 border-l-2 border-border/80 pl-5 ml-1.5">
                {(interactions ?? []).map((i) => (
                  <li key={i.id} className="relative">
                    <span
                      className="absolute -left-[25px] top-1.5 h-2.5 w-2.5 rounded-full border-2 border-card bg-primary ring-2 ring-primary/15"
                      aria-hidden
                    />
                    <p className="text-sm font-medium text-foreground">{i.summary}</p>
                    <p className="mt-0.5 text-xs text-muted-foreground">
                      {formatDateTime(i.at)} · <span className="capitalize">{i.direction}</span>
                      {i.language ? ` · ${i.language}` : ''}
                      {i.actor ? ` · ${i.actor}` : ''}
                    </p>
                  </li>
                ))}
              </ol>
            )}
          </SectionCard>

          <SectionCard title="Related account / group" description="Consented first-party links only — never private conversations">
            {edges.length > 0 ? (
              <ul className="space-y-2 text-sm">
                {edges.map((e, idx) => (
                  <li key={idx} className="flex flex-wrap items-center gap-2 rounded-lg border border-border/80 bg-muted/20 p-3">
                    <Badge variant="secondary">{e.from === lead.id ? e.to : e.from}</Badge>
                    <span className="text-foreground">{e.relationship}</span>
                    <Badge variant="outline" className="ml-auto">{e.evidenceConfidence} confidence</Badge>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-muted-foreground">No related household, organisation or referral links found for this lead.</p>
            )}
          </SectionCard>
        </div>

        <div className="space-y-5">
          <SectionCard title="Lead score" description="Fit, Intent and Confidence are separate measures">
            <div className="mb-4 flex items-baseline gap-2.5 rounded-xl border border-border/75 bg-muted/30 p-3.5">
              <span className="text-3xl font-semibold tracking-tight tabular-nums text-foreground">{lead.score}</span>
              <span className="text-xs leading-snug text-muted-foreground">
                overall priority score (0–100, not a conversion probability)
              </span>
            </div>
            <div className="space-y-3">
              <ScoreRow label="Fit" value={lead.fitScore} expl="How well the requirement matches your business" />
              <ScoreRow label="Intent" value={lead.intentScore} expl="How actively the lead is showing buying interest" />
              <ScoreRow label="Confidence" value={lead.confidence} expl="How much reliable information supports the assessment" />
            </div>
            <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-border/70 pt-3.5">
              <StatusBadge variant={temperatureVariant(lead.temperature)} label={`${lead.temperature} lead`} />
              <Button variant="ghost" size="sm" onClick={() => setScoreOpen(true)}>
                <BrainCircuit className="h-3.5 w-3.5" /> Why this score?
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="w-full"
                disabled={scoreLead.isPending}
                onClick={() =>
                  scoreLead.mutate(lead.id, {
                    onSuccess: (r) => toast({ title: 'AI score updated', description: `Status: ${r.scoringStatus} (${r.modelVersion})` }),
                    onError: (e) => toast({ title: 'Scoring failed', description: e.message, variant: 'destructive' }),
                  })
                }
              >
                <RefreshCw className={`h-3.5 w-3.5 ${scoreLead.isPending ? 'animate-spin' : ''}`} />
                {scoreLead.isPending ? 'Refreshing score…' : 'Refresh AI score'}
              </Button>
            </div>
          </SectionCard>

          <SectionCard title="Consent summary">
            <div className="space-y-3 text-sm">
              <div className="flex items-center justify-between rounded-lg border border-border/75 bg-muted/25 px-3 py-2">
                <span className="text-xs font-medium text-muted-foreground">Marketing consent</span>
                <StatusBadge variant={consentVariant(lead.consentStatus)} label={lead.consentStatus} />
              </div>
              <p className="text-xs leading-relaxed text-muted-foreground">
                {lead.consentStatus === 'granted'
                  ? 'Valid consent on record. Automated sends still pass the pre-flight check before each message.'
                  : lead.consentStatus === 'withdrawn'
                    ? 'Consent withdrawn — this contact is suppressed from automated messaging.'
                    : 'Marketing consent missing — service replies are allowed, marketing sends are blocked.'}
              </p>
              <Button variant="outline" size="sm" asChild className="w-full">
                <Link to="/compliance"><ShieldCheck className="h-3.5 w-3.5" /> Update consent</Link>
              </Button>
            </div>
          </SectionCard>

          <SectionCard title="Owner actions">
            <div className="space-y-2.5">
              <Select value={lead.status} onValueChange={(v) => setStatus(v as LeadStatus)}>
                <SelectTrigger aria-label="Change status"><SelectValue /></SelectTrigger>
                <SelectContent>
                  {['new', 'contacted', 'qualified', 'won', 'lost'].map((s) => (
                    <SelectItem key={s} value={s} className="capitalize">{s}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <div className="grid grid-cols-2 gap-2">
                <Button variant="outline" size="sm" onClick={() => toast({ title: 'Backend connection required', description: 'Reassignment is available when the backend API is connected.' })}>
                  Reassign
                </Button>
                <Button variant="outline" size="sm" onClick={() => toast({ title: 'Backend connection required', description: 'Duplicate merge is available when the backend API is connected.' })}>
                  <Merge className="h-3.5 w-3.5" /> Merge
                </Button>
                <Button variant="outline" size="sm" onClick={() => toast({ title: 'Backend connection required', description: 'CSV export is available when the backend API is connected.' })}>
                  <FileDown className="h-3.5 w-3.5" /> Export
                </Button>
                <Button variant="outline" size="sm" asChild>
                  <Link to={`/intelligence?lead=${lead.id}`}>View intelligence</Link>
                </Button>
              </div>
            </div>
          </SectionCard>
        </div>
      </div>

      <Dialog open={noteOpen} onOpenChange={setNoteOpen}>
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <DialogTitle>Add note</DialogTitle>
            <DialogDescription>Notes are internal — the customer never sees them.</DialogDescription>
          </DialogHeader>
          <Textarea rows={4} value={noteText} onChange={(e) => setNoteText(e.target.value)} placeholder="e.g. Prefers evening calls, wants delivery before Pongal…" aria-label="Note text" />
          <DialogFooter>
            <Button variant="outline" onClick={() => setNoteOpen(false)}>Cancel</Button>
            <Button
              onClick={() => {
                if (!noteText.trim()) { toast({ title: 'Note is empty', variant: 'destructive' }); return; }
                updateLead.mutate(
                  { id: lead.id, patch: { notes: noteText } },
                  { onSuccess: () => { toast({ title: 'Note saved' }); setNoteOpen(false); setNoteText(''); } }
                );
              }}
            >
              Save note
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={editOpen} onOpenChange={setEditOpen}>
        <DialogContent className="sm:max-w-md">
          <DialogHeader><DialogTitle>Edit lead — {lead.name}</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div className="space-y-1.5"><Label>Requirement</Label><Textarea rows={3} value={editReq} onChange={(e) => setEditReq(e.target.value)} /></div>
            <div className="space-y-1.5"><Label>Location</Label><Input value={editLoc} onChange={(e) => setEditLoc(e.target.value)} /></div>
            <div className="space-y-1.5"><Label>Budget range</Label><Input value={editBudget} onChange={(e) => setEditBudget(e.target.value)} /></div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setEditOpen(false)}>Cancel</Button>
            <Button
              onClick={() =>
                updateLead.mutate(
                  { id: lead.id, patch: { requirement: editReq, location: editLoc, budgetRange: editBudget } },
                  { onSuccess: () => { setEditOpen(false); toast({ title: 'Lead updated' }); } }
                )
              }
            >
              Save changes
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={scoreOpen} onOpenChange={setScoreOpen}>
        <DialogContent className="max-h-[85vh] overflow-y-auto sm:max-w-lg">
          <DialogHeader>
            <DialogTitle>Why this score?</DialogTitle>
            <DialogDescription>Plain-language reasons behind the current assessment.</DialogDescription>
          </DialogHeader>
          <div className="space-y-4 text-sm">
            <div>
              <p className="font-semibold">Fit — {lead.fitScore}/100</p>
              <ul className="mt-1 list-disc space-y-1 pl-5 text-muted-foreground">{(reasons?.fit ?? []).map((r, i) => <li key={i}>{r}</li>)}</ul>
            </div>
            <div>
              <p className="font-semibold">Intent — {lead.intentScore}/100</p>
              <ul className="mt-1 list-disc space-y-1 pl-5 text-muted-foreground">{(reasons?.intent ?? []).map((r, i) => <li key={i}>{r}</li>)}</ul>
            </div>
            <div>
              <p className="font-semibold">Confidence — {lead.confidence}/100</p>
              <ul className="mt-1 list-disc space-y-1 pl-5 text-muted-foreground">{(reasons?.confidence ?? []).map((r, i) => <li key={i}>{r}</li>)}</ul>
            </div>
            <div>
              <p className="mb-1.5 font-semibold">Top reason codes</p>
              {(reasons?.top ?? []).map((t) => (
                <div key={t.code} className="mb-2 rounded-lg border border-border/80 bg-muted/25 p-2.5">
                  <code className="font-mono text-[11px] font-medium text-primary">{t.code}</code>
                  <p className="mt-0.5 text-xs text-muted-foreground">{t.explanation}</p>
                </div>
              ))}
            </div>
            <p className="flex items-start gap-2 rounded-lg border border-border/75 bg-muted/40 p-3 text-xs text-muted-foreground">
              <Info className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden />
              {dataMode === 'demo'
                ? 'Explanation built from the available account data and the same scoring structure.'
                : 'Scores update as the backend processes new interactions.'}
            </p>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}

function InfoRow({ label, value, icon }: { label: string; value: React.ReactNode; icon?: React.ReactNode }) {
  return (
    <div className="space-y-1">
      <p className="text-xs text-muted-foreground">{label}</p>
      <div className="flex items-center gap-1.5 text-sm font-medium text-foreground">{icon}{value}</div>
    </div>
  );
}

function ScoreRow({ label, value, expl }: { label: string; value: number; expl: string }) {
  return (
    <div>
      <div className="flex items-center justify-between text-sm">
        <span className="font-medium text-foreground">{label}</span>
        <span className="tabular-nums font-semibold text-foreground">{value}/100</span>
      </div>
      <ScoreBar value={value} className="mt-1.5" />
      <p className="mt-1 text-xs text-muted-foreground">{expl}</p>
    </div>
  );
}
