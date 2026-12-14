import { useMemo, useState } from 'react';
import { toast } from '@/hooks/use-toast';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Skeleton } from '@/components/ui/skeleton';
import { Progress } from '@/components/ui/progress';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { PageHeader, SectionCard, StatCard, ApiErrorAlert, EmptyState } from '@/components/shared/PageParts';
import { StatusBadge, consentVariant } from '@/components/shared/StatusBadge';
import { useFollowUps, useFollowUpSequences, useApproveFollowUp, useUpdateFollowUpAction, useLead, useConversation, useSendMessage } from '@/hooks/useApi';
import { preflightService } from '@/services';
import { timeSince, formatDateTime, initials } from '@/lib/format';
import { cn } from '@/lib/utils';
import {
  AlertTriangle,
  Ban,
  BatteryLow,
  CalendarCheck,
  CheckCircle2,
  Clock,
  MessageSquare,
  PauseCircle,
  Send,
  ShieldCheck,
  Sparkles,
  XCircle,
} from 'lucide-react';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import type { FollowUp } from '@/types';

const fatigueLabel = (score: number) =>
  score < 30 ? 'Low fatigue' : score < 60 ? 'Moderate fatigue' : 'High fatigue';

const backOffOptions: { value: FollowUp['backOffAction']; label: string }[] = [
  { value: 'continue', label: 'Continue as planned' },
  { value: 'slow_down', label: 'Slow down' },
  { value: 'value_only', label: 'Value-only message' },
  { value: 'pause_ask', label: 'Pause and ask preference' },
  { value: 'stop_suppress', label: 'Stop and suppress' },
];

export default function FollowUps() {
  const { data: followUps, isLoading, isError, error, refetch } = useFollowUps();
  const approve = useApproveFollowUp();
  const updateAction = useUpdateFollowUpAction();
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const counts = useMemo(() => {
    const rows = followUps ?? [];
    return {
      pending: rows.filter((f) => f.status === 'pending').length,
      approval: rows.filter((f) => f.status === 'awaiting_approval').length,
      scheduled: rows.filter((f) => f.status === 'scheduled').length,
      paused: rows.filter((f) => f.status === 'paused').length,
      suppressed: rows.filter((f) => f.status === 'suppressed').length,
    };
  }, [followUps]);

  const selected = (followUps ?? []).find((f) => f.id === selectedId) ?? null;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Follow-up Assistant"
        description="Respond quickly while protecting customer trust. Every send passes the consent pre-flight check."
      />
      {isError && <ApiErrorAlert error={error} onRetry={() => refetch()} />}

      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-5">
        <StatCard
          label="Pending responses"
          value={String(counts.pending)}
          loading={isLoading}
          icon={<Clock className="h-3.5 w-3.5" />}
          tone="primary"
        />
        <StatCard
          label="Awaiting approval"
          value={String(counts.approval)}
          hint="Owner review required"
          loading={isLoading}
          icon={<AlertTriangle className="h-3.5 w-3.5" />}
          tone="warning"
        />
        <StatCard
          label="Scheduled"
          value={String(counts.scheduled)}
          loading={isLoading}
          icon={<CalendarCheck className="h-3.5 w-3.5" />}
          tone="success"
        />
        <StatCard
          label="Paused sequences"
          value={String(counts.paused)}
          loading={isLoading}
          icon={<PauseCircle className="h-3.5 w-3.5" />}
        />
        <StatCard
          label="Suppressed contacts"
          value={String(counts.suppressed)}
          loading={isLoading}
          icon={<Ban className="h-3.5 w-3.5" />}
          tone="danger"
        />
      </div>

      <div className="grid gap-5 lg:grid-cols-5">
        <SectionCard className="lg:col-span-2" title="Follow-up inbox" description="Sorted by waiting time">
          {isLoading && (
            <div className="space-y-2.5">
              {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-24 w-full" />)}
            </div>
          )}
          <div className="space-y-2.5">
            {(followUps ?? []).map((fu) => (
              <FollowUpCard
                key={fu.id}
                fu={fu}
                selected={selectedId === fu.id}
                onSelect={() => setSelectedId(fu.id)}
              />
            ))}
          </div>
        </SectionCard>

        <div className="space-y-5 lg:col-span-3">
          {selected ? (
            <ConversationPanel fu={selected} />
          ) : (
            <SectionCard title="Conversation" description="Select a lead from the inbox to view the conversation and recommended action.">
              <EmptyState
                icon={<MessageSquare className="h-5 w-5" />}
                title="No conversation selected"
                description="Choose any contact on the left to inspect their messages, generate a reply, or run a consent pre-flight check."
              />
            </SectionCard>
          )}

          {selected && (
            <SectionCard
              title="Back-off governor"
              description="Protects customer trust by detecting message fatigue and recommending respectful pacing."
            >
              <div className="space-y-4">
                <div>
                  <div className="mb-1.5 flex items-center justify-between text-sm">
                    <span className="flex items-center gap-1.5 font-medium text-foreground">
                      <BatteryLow className="h-4 w-4 text-muted-foreground" aria-hidden /> Fatigue indicator
                    </span>
                    <StatusBadge
                      variant={selected.fatigueScore >= 60 ? 'danger' : selected.fatigueScore >= 30 ? 'warning' : 'success'}
                      label={`${fatigueLabel(selected.fatigueScore)} (${selected.fatigueScore}/100)`}
                      withIcon={false}
                    />
                  </div>
                  <Progress
                    value={selected.fatigueScore}
                    className={cn(
                      'h-2',
                      selected.fatigueScore >= 60
                        ? '[&>div]:bg-danger'
                        : selected.fatigueScore >= 30
                          ? '[&>div]:bg-amber-500'
                          : '[&>div]:bg-success'
                    )}
                    aria-label={`Fatigue score ${selected.fatigueScore} of 100`}
                  />
                </div>
                <p className="rounded-lg border border-border/75 bg-muted/35 p-3 text-xs leading-relaxed text-muted-foreground">
                  <span className="font-semibold text-foreground">Why: </span>
                  {selected.reason}. Recommended action —{' '}
                  <span className="font-semibold text-foreground">
                    {backOffOptions.find((o) => o.value === selected.backOffAction)?.label}
                  </span>.
                </p>
                <div className="flex flex-wrap gap-2">
                  {selected.status === 'awaiting_approval' && (
                    <Button
                      size="sm"
                      disabled={approve.isPending}
                      onClick={() =>
                        approve.mutate(selected.id, {
                          onSuccess: () => toast({ title: 'Follow-up approved and scheduled' }),
                          onError: (err) => toast({ title: 'Approval blocked', description: err.message, variant: 'destructive' }),
                        })
                      }
                    >
                      <CheckCircle2 className="h-3.5 w-3.5" aria-hidden /> Approve follow-up
                    </Button>
                  )}
                  {backOffOptions.map((o) => (
                    <Button
                      key={o.value}
                      size="sm"
                      variant={o.value === selected.backOffAction ? 'default' : 'outline'}
                      onClick={() =>
                        updateAction.mutate(
                          { id: selected.id, action: o.value },
                          { onSuccess: () => toast({ title: `Back-off action set: ${o.label}` }) }
                        )
                      }
                    >
                      {o.label}
                    </Button>
                  ))}
                </div>
              </div>
            </SectionCard>
          )}
        </div>
      </div>

      <SectionCard
        title="Hard communication rules"
        description="Non-negotiable system rules — the AI score can never trigger a message by itself."
      >
        <ul className="grid gap-2.5 text-xs sm:grid-cols-2 lg:grid-cols-3">
          {[
            'Withdrawn consent blocks all automated communication.',
            'Missing required consent blocks marketing sends.',
            'Quiet hours 21:00–08:00 IST are respected.',
            'Cross-channel frequency caps are respected.',
            'Suppressed contacts cannot be automatically contacted.',
            'Low-confidence responses require owner review.',
            'First-time message types require owner approval in this MVP.',
          ].map((rule) => (
            <li key={rule} className="flex items-start gap-2.5 rounded-lg border border-border/75 bg-muted/20 p-3 text-foreground/90">
              <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-primary" aria-hidden />
              <span className="leading-relaxed">{rule}</span>
            </li>
          ))}
        </ul>
      </SectionCard>

      <SequenceDesigner />
    </div>
  );
}

function FollowUpCard({ fu, selected, onSelect }: { fu: FollowUp; selected: boolean; onSelect: () => void }) {
  const { data: lead } = useLead(fu.leadId);
  const name = lead?.name ?? fu.leadId;
  return (
    <button
      type="button"
      onClick={onSelect}
      className={cn(
        'w-full rounded-xl border p-3.5 text-left transition-all duration-150',
        selected
          ? 'border-primary/60 bg-primary/[0.04] shadow-sm ring-1 ring-primary/20'
          : 'border-border/80 bg-card hover:border-border hover:bg-muted/35'
      )}
      aria-pressed={selected}
    >
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <Avatar className="h-7 w-7 shrink-0">
            <AvatarFallback className="bg-secondary text-[10px] font-semibold text-secondary-foreground">
              {initials(name)}
            </AvatarFallback>
          </Avatar>
          <p className="truncate text-sm font-semibold text-foreground">{name}</p>
        </div>
        <StatusBadge
          variant={fu.status === 'suppressed' ? 'danger' : fu.status === 'paused' ? 'warning' : fu.status === 'scheduled' ? 'success' : 'info'}
          label={fu.status.replace('_', ' ')}
          withIcon={false}
        />
      </div>
      <p className="mt-2 line-clamp-1 text-xs text-muted-foreground">{fu.lastMessage}</p>
      <div className="mt-2.5 flex flex-wrap items-center gap-1.5 text-[11px] text-muted-foreground">
        <Clock className="h-3 w-3" aria-hidden /> {timeSince(fu.lastMessageAt)}
        <span aria-hidden>·</span> {fu.language}
        {lead && (
          <>
            <span aria-hidden>·</span>
            <StatusBadge variant={consentVariant(lead.consentStatus)} label={lead.consentStatus} withIcon={false} />
          </>
        )}
      </div>
      <p className="mt-2 rounded-md bg-primary/5 px-2 py-1 text-[11px] font-medium text-primary">
        Recommended: {fu.recommendedAction}
      </p>
    </button>
  );
}

function ConversationPanel({ fu }: { fu: FollowUp }) {
  const { data: lead } = useLead(fu.leadId);
  const { data: messages, isLoading } = useConversation(fu.leadId);
  const send = useSendMessage(fu.leadId);
  const approve = useApproveFollowUp();
  const [draft, setDraft] = useState('');
  const [suggestion, setSuggestion] = useState<string | null>(null);
  const [preflight, setPreflight] = useState<Awaited<ReturnType<typeof preflightService.check>> | null>(null);

  const runPreflight = async () => {
    const result = await preflightService.check({
      consentStatus: lead?.consentStatus ?? 'missing',
      channel: 'whatsapp',
      messagesLast7Days: Math.floor(fu.fatigueScore / 25),
      hourOfDay: new Date().getHours(),
      suppressed: fu.status === 'suppressed',
    });
    setPreflight(result);
    return result;
  };

  const sendDraft = async (body: string, sender: 'owner' | 'assistant') => {
    const pf = await runPreflight();
    if (pf.decision === 'Blocked') {
      toast({ title: 'Blocked by consent rules', description: pf.consent.reason, variant: 'destructive' });
      return;
    }
    if (pf.decision === 'Requires owner review') {
      toast({ title: 'Owner review required', description: `${pf.frequencyCap.reason} ${pf.quietHours.reason}` });
      return;
    }
    send.mutate(
      { body, sender },
      {
        onSuccess: () => {
          toast({ title: 'Message saved (sandbox)', description: 'Persisted in workspace — no real WhatsApp webhook connected.' });
          setDraft('');
          setSuggestion(null);
        },
        onError: (err) => {
          toast({ title: 'Blocked by backend', description: err.message, variant: 'destructive' });
        },
      }
    );
  };

  return (
    <SectionCard
      title={`Conversation — ${lead?.name ?? fu.leadId}`}
      description={lead ? `Preferred language: ${lead.language} · Consent: ${lead.consentStatus}` : undefined}
      actions={
        lead && <StatusBadge variant={consentVariant(lead.consentStatus)} label={`consent: ${lead.consentStatus}`} />
      }
    >
      <div className="mb-4 max-h-72 space-y-2.5 overflow-y-auto rounded-xl border border-border/80 bg-muted/25 p-3.5">
        {isLoading && <Skeleton className="h-24 w-full" />}
        {(messages ?? []).map((m) => (
          <div key={m.id} className={cn('flex', m.sender === 'customer' ? 'justify-start' : 'justify-end')}>
            <div
              className={cn(
                'max-w-[82%] rounded-xl px-3.5 py-2 text-sm shadow-sm',
                m.sender === 'customer'
                  ? 'border border-border/80 bg-card text-foreground'
                  : m.sender === 'assistant'
                    ? 'border border-primary/25 bg-primary/10 text-foreground'
                    : 'bg-secondary text-secondary-foreground'
              )}
            >
              <p className="mb-0.5 text-[10.5px] font-medium text-muted-foreground">
                {m.sender === 'customer' ? 'Customer' : m.sender === 'assistant' ? 'Assistant (draft)' : 'You'} · {formatDateTime(m.at)}
                {m.language ? ` · ${m.language}` : ''}
              </p>
              <p className="leading-relaxed">{m.body}</p>
            </div>
          </div>
        ))}
        {(messages ?? []).length === 0 && !isLoading && (
          <p className="py-8 text-center text-sm text-muted-foreground">No conversation history for this lead.</p>
        )}
      </div>

      {suggestion && (
        <div className="mb-3 rounded-xl border border-primary/25 bg-primary/5 p-3.5 text-sm">
          <p className="mb-1.5 flex items-center gap-1.5 text-xs font-semibold text-primary">
            <Sparkles className="h-3.5 w-3.5" aria-hidden /> Suggested response ({fu.language})
          </p>
          <p className="leading-relaxed text-foreground">{suggestion}</p>
          <div className="mt-3 flex gap-2">
            <Button size="sm" onClick={() => sendDraft(suggestion, 'assistant')}>Approve & send</Button>
            <Button size="sm" variant="outline" onClick={() => setDraft(suggestion)}>Edit first</Button>
          </div>
        </div>
      )}

      <div className="flex gap-2">
        <Input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Type a reply… (messages are saved locally and not delivered)"
          aria-label="Message composer"
          onKeyDown={(e) => { if (e.key === 'Enter' && draft.trim()) sendDraft(draft, 'owner'); }}
        />
        <Button size="icon" aria-label="Send message" disabled={!draft.trim()} onClick={() => sendDraft(draft, 'owner')}>
          <Send className="h-4 w-4" aria-hidden />
        </Button>
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-2">
        <Button
          variant="outline"
          size="sm"
          onClick={() => {
            const lang = fu.language;
            const samples: Record<string, string> = {
              Tamil: 'வணக்கம்! உங்கள் கேள்விக்கு மகிழ்ச்சி — விலை பட்டியலை இணைத்துள்ளோம், பார்த்து சொல்லுங்கள்.',
              Tanglish: 'Hi! Price list anupirukken, ithu paathu sollunga — best rate kandupidipom.',
              Hinglish: 'Namaste! Rates bhej diye hain, jab time mile toh batayein — koi bhi sawaal ho pooch lijiye.',
              Hindi: 'नमस्ते! कीमत सूची भेज दी है, कृपया देखकर बताइए।',
              English: 'Hello! Sharing the price list you asked for — happy to help with any questions.',
            };
            setSuggestion(samples[lang] ?? samples.English);
          }}
        >
          <Sparkles className="h-3.5 w-3.5" /> Suggest response
        </Button>
        <Button
          variant="outline"
          size="sm"
          onClick={() => runPreflight().then((r) => toast({ title: `Pre-flight result: ${r.decision}`, description: r.consent.reason }))}
        >
          <ShieldCheck className="h-3.5 w-3.5" /> Run consent pre-flight
        </Button>
        <Button
          size="sm"
          variant="secondary"
          disabled={fu.status === 'awaiting_approval' || approve.isPending}
          onClick={() => approve.mutate(fu.id, { onSuccess: () => toast({ title: 'Follow-up approved', description: 'Queued for owner review in the consent-checked send window.' }) })}
        >
          <CheckCircle2 className="h-3.5 w-3.5" /> Approve follow-up
        </Button>
      </div>

      {preflight && (
        <div className="mt-4 space-y-2 rounded-xl border border-border/80 bg-muted/25 p-3.5 text-xs">
          <div className="flex items-center justify-between">
            <span className="font-semibold text-foreground">Consent pre-flight result</span>
            <StatusBadge
              variant={preflight.decision === 'Allowed' ? 'success' : preflight.decision === 'Blocked' ? 'danger' : 'warning'}
              label={preflight.decision}
              withIcon={false}
            />
          </div>
          <div className="space-y-1.5 border-t border-border/70 pt-2">
            {[preflight.consent, preflight.frequencyCap, preflight.quietHours, preflight.suppression].map((r, i) => (
              <div key={i} className="flex items-start gap-2 text-muted-foreground">
                {r.allowed ? (
                  <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-success" />
                ) : (
                  <XCircle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-danger" />
                )}
                <span>{r.reason}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </SectionCard>
  );
}

function SequenceDesigner() {
  const { data: sequences = [] } = useFollowUpSequences();
  const [previewSeq, setPreviewSeq] = useState<string | null>(null);
  const seq = sequences.find((s) => s.id === previewSeq);

  return (
    <SectionCard
      title="Sequence designer"
      description="Editable templates with language variants. Every send includes a consent pre-flight result before approval."
    >
      <div className="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
        {sequences.map((s) => (
          <div key={s.id} className="flex flex-col justify-between rounded-xl border border-border/80 bg-muted/15 p-4 transition-colors hover:bg-card hover:shadow-card">
            <div>
              <p className="text-sm font-semibold text-foreground">{s.name}</p>
              <p className="mt-1 text-xs text-muted-foreground">Trigger: {s.trigger}</p>
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                <Badge variant="secondary">{s.steps} steps</Badge>
                {s.requiresApproval && (
                  <Badge variant="warning" className="gap-1">
                    <AlertTriangle className="h-2.5 w-2.5" /> approval required
                  </Badge>
                )}
              </div>
              <p className="mt-2 text-[11px] text-muted-foreground">Languages: {s.languages.join(', ')}</p>
            </div>
            <Button variant="outline" size="sm" className="mt-3 w-fit" onClick={() => setPreviewSeq(s.id)}>
              Preview template
            </Button>
          </div>
        ))}
      </div>

      {seq && (
        <Dialog open onOpenChange={() => setPreviewSeq(null)}>
          <DialogContent className="sm:max-w-md">
            <DialogHeader><DialogTitle>Preview — {seq.name}</DialogTitle></DialogHeader>
            <div className="space-y-3 rounded-xl border border-border/80 bg-muted/30 p-4 text-sm">
              <div>
                <p className="text-xs font-medium text-muted-foreground">Step 1 of {seq.steps} · English variant</p>
                <p className="mt-1 leading-relaxed">
                  Hello! Thank you for reaching out to Ananya Handicrafts. We received your enquiry and will share details within the next few hours.
                </p>
              </div>
              <div className="border-t border-border/70 pt-3">
                <p className="text-xs font-medium text-muted-foreground">Tamil variant</p>
                <p className="mt-1 leading-relaxed">
                  வணக்கம்! உங்கள் விசாரணை கிடைத்தது. விரைவில் விவரங்களை பகிர்கிறோம்.
                </p>
              </div>
              <p className="flex items-center gap-1.5 border-t border-border/70 pt-2.5 text-xs text-muted-foreground">
                <Ban className="h-3.5 w-3.5 shrink-0" aria-hidden />
                Pre-flight check runs before every send; blocked contacts are skipped automatically.
              </p>
            </div>
          </DialogContent>
        </Dialog>
      )}
    </SectionCard>
  );
}
