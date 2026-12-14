import { useMemo, useState } from 'react';
import { AlertTriangle, Ban, CheckCircle2, Info, ShieldCheck, ShieldOff, Users, XCircle } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { PageHeader, SectionCard, StatCard, ApiErrorAlert, EmptyState } from '@/components/shared/PageParts';
import { StatusBadge, consentVariant } from '@/components/shared/StatusBadge';
import { qk, useAuditLog, useConsents, useUpdateConsent } from '@/hooks/useApi';
import { useQueryClient } from '@tanstack/react-query';
import { auditService, preflightService, type PreflightResult } from '@/services';
import { formatDateTime } from '@/lib/format';
import { toast } from '@/hooks/use-toast';
import type { ConsentChannel, ConsentRecord } from '@/types';

export default function Compliance() {
  const qc = useQueryClient();
  const { data: consents, isLoading, isError, error, refetch } = useConsents();
  const { data: auditRows = [] } = useAuditLog();
  const updateConsent = useUpdateConsent();

  const [statusFilter, setStatusFilter] = useState('all');
  const [selectedContactId, setSelectedContactId] = useState('con-1');
  const [channel, setChannel] = useState<ConsentChannel>('whatsapp');
  const [purpose, setPurpose] = useState('Marketing updates');
  const [msgs7d, setMsgs7d] = useState(1);
  const [hourIst, setHourIst] = useState(14);
  const [preflightRes, setPreflightRes] = useState<PreflightResult | null>(null);
  const [checking, setChecking] = useState(false);

  const summary = useMemo(() => {
    const rows = consents ?? [];
    return {
      total: rows.length,
      granted: rows.filter((c) => c.status === 'granted').length,
      missing: rows.filter((c) => c.status === 'missing').length,
      withdrawn: rows.filter((c) => c.status === 'withdrawn').length,
      blocked: auditRows.filter((a) => a.decision === 'Blocked').length,
    };
  }, [consents, auditRows]);

  const filtered = useMemo(() => {
    const rows = consents ?? [];
    if (statusFilter === 'all') return rows;
    return rows.filter((c) => c.status === statusFilter);
  }, [consents, statusFilter]);

  const runPreflight = async () => {
    const contact = (consents ?? []).find((c) => c.id === selectedContactId) ?? consents?.[0];
    if (!contact) return;
    setChecking(true);
    try {
      const res = await preflightService.check({
        consentStatus: contact.status,
        channel,
        messagesLast7Days: msgs7d,
        hourOfDay: hourIst,
        suppressed: contact.status === 'withdrawn' || contact.status === 'blocked',
      });
      setPreflightRes(res);
      auditService.append({
        actor: 'Owner (Pre-flight)',
        action: `Pre-flight (${purpose})`,
        entity: `${contact.contactName} (${channel})`,
        decision: res.decision,
        reason: res.consent.reason,
      });
      qc.invalidateQueries({ queryKey: qk.auditLog() });
    } catch (err) {
      toast({ title: 'Pre-flight check failed', description: err instanceof Error ? err.message : 'Backend error', variant: 'destructive' });
    } finally {
      setChecking(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Consent & Compliance Centre"
        description="Deterministic DPDP-aligned consent ledger, communication pre-flight checks, and audit trail. Consent rules cannot be overridden by AI scores."
      />
      {isError && <ApiErrorAlert error={error} onRetry={() => refetch()} />}

      <div className="flex items-start gap-2.5 rounded-xl border border-info/25 bg-info/10 p-3.5 text-xs leading-relaxed text-foreground">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-info" />
        <span>
          This interface operationalizes configurable consent, quiet-hour, and frequency-cap guardrails. It is not legal certification — verify settings against applicable DPDP / telecom rules before production sends.
        </span>
      </div>

      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-5">
        <StatCard label="Total contacts" value={String(summary.total)} loading={isLoading} icon={<Users className="h-3.5 w-3.5" />} tone="primary" />
        <StatCard label="Valid consent" value={String(summary.granted)} loading={isLoading} icon={<ShieldCheck className="h-3.5 w-3.5" />} tone="success" />
        <StatCard label="Missing consent" value={String(summary.missing)} loading={isLoading} icon={<AlertTriangle className="h-3.5 w-3.5" />} tone="warning" />
        <StatCard label="Withdrawn" value={String(summary.withdrawn)} loading={isLoading} icon={<ShieldOff className="h-3.5 w-3.5" />} tone="danger" />
        <StatCard label="Recent blocked sends" value={String(summary.blocked)} loading={isLoading} icon={<Ban className="h-3.5 w-3.5" />} tone="danger" />
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <SectionCard
          className="lg:col-span-5 h-fit"
          title="Communication pre-flight checker"
          description="Test whether a message is permitted before sending"
        >
          <div className="space-y-3.5">
            <div className="space-y-1.5">
              <Label>Select contact</Label>
              <Select value={selectedContactId} onValueChange={setSelectedContactId}>
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  {(consents ?? []).map((c) => (
                    <SelectItem key={c.id} value={c.id}>{c.contactName} — {c.status}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label>Purpose</Label>
                <Select value={purpose} onValueChange={setPurpose}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Marketing updates">Marketing updates</SelectItem>
                    <SelectItem value="Transactional update">Transactional update</SelectItem>
                    <SelectItem value="Appointment reminder">Appointment reminder</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label>Channel</Label>
                <Select value={channel} onValueChange={(v) => setChannel(v as ConsentChannel)}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="whatsapp">WhatsApp</SelectItem>
                    <SelectItem value="sms">SMS</SelectItem>
                    <SelectItem value="email">Email</SelectItem>
                    <SelectItem value="call">Call</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label>Messages sent (last 7d)</Label>
                <Input type="number" min={0} max={10} value={msgs7d} onChange={(e) => setMsgs7d(Number(e.target.value))} />
              </div>
              <div className="space-y-1.5">
                <Label>Send hour IST (0–23)</Label>
                <Input type="number" min={0} max={23} value={hourIst} onChange={(e) => setHourIst(Number(e.target.value))} />
              </div>
            </div>
            <Button className="w-full" onClick={runPreflight} disabled={checking}>
              <ShieldCheck className="h-4 w-4" />
              {checking ? 'Checking rules…' : 'Run pre-flight check'}
            </Button>

            {preflightRes && (
              <div className="mt-3 space-y-2.5 rounded-xl border border-border/80 bg-muted/25 p-3.5 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-sm text-foreground">Final decision</span>
                  <StatusBadge
                    variant={preflightRes.decision === 'Allowed' ? 'success' : preflightRes.decision === 'Blocked' ? 'danger' : 'warning'}
                    label={preflightRes.decision}
                  />
                </div>
                {[
                  { name: 'Consent check', item: preflightRes.consent },
                  { name: 'Frequency cap', item: preflightRes.frequencyCap },
                  { name: 'Quiet hours', item: preflightRes.quietHours },
                  { name: 'Suppression list', item: preflightRes.suppression },
                ].map((row) => (
                  <div key={row.name} className="flex items-start gap-2 pt-2 border-t border-border/60">
                    {row.item.allowed ? (
                      <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-success" />
                    ) : (
                      <XCircle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-danger" />
                    )}
                    <div>
                      <span className="font-semibold text-foreground">{row.name}: </span>
                      <span className="text-muted-foreground">{row.item.reason}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </SectionCard>

        <SectionCard
          className="lg:col-span-7"
          title="Consent ledger"
          description="Authoritative consent records with policy version and evidence"
          noPadding
          actions={
            <Select value={statusFilter} onValueChange={setStatusFilter}>
              <SelectTrigger className="h-8 w-36 text-xs"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All statuses</SelectItem>
                <SelectItem value="granted">Granted</SelectItem>
                <SelectItem value="missing">Missing</SelectItem>
                <SelectItem value="withdrawn">Withdrawn</SelectItem>
                <SelectItem value="expired">Expired</SelectItem>
              </SelectContent>
            </Select>
          }
        >
          {isLoading && <div className="p-5"><Skeleton className="h-44 w-full" /></div>}
          {!isLoading && filtered.length === 0 ? (
            <EmptyState
              icon={<ShieldCheck className="h-5 w-5" />}
              title="No consent records match"
              description="Switch to All statuses to inspect the full consent ledger."
              action={<Button size="sm" variant="outline" onClick={() => setStatusFilter('all')}>Show all</Button>}
            />
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Contact</TableHead>
                    <TableHead>Purpose & Channel</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Method & Policy</TableHead>
                    <TableHead>Timestamp</TableHead>
                    <TableHead>Update</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filtered.map((c) => (
                    <TableRow key={c.id}>
                      <TableCell>
                        <p className="font-semibold text-xs text-foreground">{c.contactName}</p>
                        <span className="font-mono text-[10.5px] text-muted-foreground">{c.evidenceRef}</span>
                      </TableCell>
                      <TableCell className="text-xs">
                        {c.purpose}<br />
                        <Badge variant="outline" className="mt-1 uppercase text-[10px]">{c.channel}</Badge>
                      </TableCell>
                      <TableCell><StatusBadge variant={consentVariant(c.status)} label={c.status} /></TableCell>
                      <TableCell className="text-xs text-muted-foreground">{c.method}<br />{c.policyVersion}</TableCell>
                      <TableCell className="text-xs tabular-nums text-muted-foreground">
                        {c.withdrawnAt ? `Withdrawn: ${formatDateTime(c.withdrawnAt)}` : c.grantedAt ? formatDateTime(c.grantedAt) : '—'}
                      </TableCell>
                      <TableCell>
                        <Select
                          value={c.status}
                          onValueChange={(v) =>
                            updateConsent.mutate(
                              { id: c.id, status: v as ConsentRecord['status'] },
                              { onSuccess: () => toast({ title: 'Consent ledger updated', description: `${c.contactName} marked as ${v}.` }) }
                            )
                          }
                        >
                          <SelectTrigger className="h-7 w-28 text-xs"><SelectValue /></SelectTrigger>
                          <SelectContent>
                            <SelectItem value="granted">Granted</SelectItem>
                            <SelectItem value="missing">Missing</SelectItem>
                            <SelectItem value="withdrawn">Withdrawn</SelectItem>
                            <SelectItem value="expired">Expired</SelectItem>
                            <SelectItem value="blocked">Blocked</SelectItem>
                          </SelectContent>
                        </Select>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </SectionCard>
      </div>

      <SectionCard
        title="Compliance & guardrail audit log"
        description="Immutable record of allowed, blocked, and review-required decisions"
        noPadding
      >
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Actor</TableHead>
                <TableHead>Action</TableHead>
                <TableHead>Entity</TableHead>
                <TableHead>Decision</TableHead>
                <TableHead>Reason</TableHead>
                <TableHead>Time</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {auditRows.map((a) => (
                <TableRow key={a.id}>
                  <TableCell className="text-xs font-medium text-foreground">{a.actor}</TableCell>
                  <TableCell className="text-xs">{a.action}</TableCell>
                  <TableCell className="text-xs">{a.entity}</TableCell>
                  <TableCell>
                    <StatusBadge
                      variant={a.decision === 'Allowed' ? 'success' : a.decision === 'Blocked' ? 'danger' : 'warning'}
                      label={a.decision}
                    />
                  </TableCell>
                  <TableCell className="text-xs text-muted-foreground">{a.reason}</TableCell>
                  <TableCell className="text-xs tabular-nums text-muted-foreground whitespace-nowrap">{formatDateTime(a.at)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </SectionCard>
    </div>
  );
}
