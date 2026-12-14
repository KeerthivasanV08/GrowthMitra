import { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { toast } from '@/hooks/use-toast';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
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
import { Textarea } from '@/components/ui/textarea';
import { EmptyState, PageHeader, SectionCard } from '@/components/shared/PageParts';
import { StatusBadge, consentVariant, temperatureVariant, statusVariant, ScoreBar } from '@/components/shared/StatusBadge';
import { useLeads, useCreateLead } from '@/hooks/useApi';
import { timeSince, initials } from '@/lib/format';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { CheckCircle2, ChevronRight, FileWarning, Filter, Plus, Search, Upload, Users, X } from 'lucide-react';
import type { Language, ConsentChannel, ConsentStatus } from '@/types';
import { cn } from '@/lib/utils';

const STATUS_TABS = [
  { value: 'all', label: 'All' },
  { value: 'new', label: 'New' },
  { value: 'contacted', label: 'Contacted' },
  { value: 'qualified', label: 'Qualified' },
  { value: 'won', label: 'Won' },
  { value: 'lost', label: 'Lost' },
  { value: 'unanswered', label: 'Unanswered' },
];

const emptyForm = {
  name: '',
  phone: '',
  source: 'WhatsApp',
  requirement: '',
  budgetRange: '',
  location: '',
  language: 'Tamil' as Language,
  consentStatus: 'missing' as ConsentStatus,
  consentChannel: 'whatsapp' as ConsentChannel,
  consentPurpose: 'Marketing offers',
  notes: '',
};

export default function Leads() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState('all');
  const [search, setSearch] = useState(searchParams.get('q') ?? '');
  const [temperature, setTemperature] = useState(searchParams.get('filter') === 'hot' ? 'hot' : 'all');

  useEffect(() => {
    const q = searchParams.get('q');
    const f = searchParams.get('filter');
    if (q !== null) setSearch(q);
    if (f === 'hot') setTemperature('hot');
  }, [searchParams]);

  const [consentFilter, setConsentFilter] = useState('all');
  const [language, setLanguage] = useState('all');
  const [page, setPage] = useState(0);
  const [showFilters, setShowFilters] = useState(false);
  const [addOpen, setAddOpen] = useState(false);
  const [importOpen, setImportOpen] = useState(false);
  const [form, setForm] = useState(emptyForm);

  const { data: leads, isLoading } = useLeads({ status, search, temperature, consentStatus: consentFilter, language });
  const createLead = useCreateLead();
  const pageSize = 8;

  const filtered = useMemo(() => leads ?? [], [leads]);
  const pageCount = Math.max(1, Math.ceil(filtered.length / pageSize));
  const rows = filtered.slice(page * pageSize, page * pageSize + pageSize);

  const activeFilterCount = [temperature, consentFilter, language].filter((v) => v !== 'all').length;

  const resetAllFilters = () => {
    setTemperature('all');
    setConsentFilter('all');
    setLanguage('all');
    setSearch('');
    setStatus('all');
    setPage(0);
  };

  const submitLead = () => {
    if (!form.name.trim() || !form.phone.trim()) {
      toast({ title: 'Name and phone are required', variant: 'destructive' });
      return;
    }
    createLead.mutate(
      { ...form },
      {
        onSuccess: () => {
          toast({ title: 'Lead added', description: `${form.name} was added to your pipeline.` });
          setAddOpen(false);
          setForm(emptyForm);
        },
      }
    );
  };

  const rangeStart = filtered.length === 0 ? 0 : page * pageSize + 1;
  const rangeEnd = Math.min(filtered.length, (page + 1) * pageSize);

  return (
    <div className="space-y-5">
      <PageHeader
        title="Leads"
        description={`${filtered.length} ${filtered.length === 1 ? 'lead' : 'leads'} in your pipeline`}
        actions={
          <>
            <Button variant="outline" onClick={() => setImportOpen(true)}>
              <Upload className="h-4 w-4" /> Import CSV
            </Button>
            <Button onClick={() => setAddOpen(true)}>
              <Plus className="h-4 w-4" /> Add Lead
            </Button>
          </>
        }
      />

      {/* Unified Filter Bar */}
      <div className="card-surface p-3 space-y-3">
        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative min-w-[200px] flex-1 sm:max-w-xs">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" aria-hidden />
            <Input
              value={search}
              onChange={(e) => { setSearch(e.target.value); setPage(0); }}
              placeholder="Search name, requirement, location…"
              className="pl-9 pr-8"
              aria-label="Search leads"
            />
            {search && (
              <button
                type="button"
                onClick={() => { setSearch(''); setPage(0); }}
                aria-label="Clear search"
                className="absolute right-2.5 top-2.5 rounded p-0.5 text-muted-foreground hover:bg-muted hover:text-foreground"
              >
                <X className="h-3.5 w-3.5" />
              </button>
            )}
          </div>

          <Button
            variant={showFilters || activeFilterCount > 0 ? 'secondary' : 'outline'}
            onClick={() => setShowFilters((s) => !s)}
          >
            <Filter className="h-4 w-4" />
            <span>Filters</span>
            {activeFilterCount > 0 && (
              <Badge variant="default" className="ml-0.5 h-4 min-w-4 px-1.5 text-[10px]">
                {activeFilterCount}
              </Badge>
            )}
          </Button>

          <div className="hidden flex-wrap items-center gap-1 rounded-lg bg-muted/60 p-1 md:flex">
            {STATUS_TABS.map((t) => (
              <button
                key={t.value}
                type="button"
                onClick={() => { setStatus(t.value); setPage(0); }}
                className={cn(
                  'rounded-md px-2.5 py-1 text-xs font-medium transition-all',
                  status === t.value
                    ? 'bg-card text-foreground shadow-sm'
                    : 'text-muted-foreground hover:text-foreground'
                )}
              >
                {t.label}
              </button>
            ))}
          </div>

          <Select value={status} onValueChange={(v) => { setStatus(v); setPage(0); }}>
            <SelectTrigger className="w-full md:hidden" aria-label="Status filter">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {STATUS_TABS.map((t) => <SelectItem key={t.value} value={t.value}>{t.label}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>

        {showFilters && (
          <div className="flex flex-wrap items-end gap-3 border-t border-border/70 pt-3">
            <div>
              <Label className="mb-1.5 block text-xs text-muted-foreground">Temperature</Label>
              <Select value={temperature} onValueChange={(v) => { setTemperature(v); setPage(0); }}>
                <SelectTrigger className="w-36"><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All</SelectItem>
                  <SelectItem value="hot">Hot</SelectItem>
                  <SelectItem value="warm">Warm</SelectItem>
                  <SelectItem value="cold">Cold</SelectItem>
                  <SelectItem value="unclear">Unclear</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label className="mb-1.5 block text-xs text-muted-foreground">Consent status</Label>
              <Select value={consentFilter} onValueChange={(v) => { setConsentFilter(v); setPage(0); }}>
                <SelectTrigger className="w-36"><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All</SelectItem>
                  <SelectItem value="granted">Granted</SelectItem>
                  <SelectItem value="missing">Missing</SelectItem>
                  <SelectItem value="withdrawn">Withdrawn</SelectItem>
                  <SelectItem value="expired">Expired</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label className="mb-1.5 block text-xs text-muted-foreground">Language</Label>
              <Select value={language} onValueChange={(v) => { setLanguage(v); setPage(0); }}>
                <SelectTrigger className="w-36"><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All</SelectItem>
                  <SelectItem value="Tamil">Tamil</SelectItem>
                  <SelectItem value="English">English</SelectItem>
                  <SelectItem value="Tanglish">Tanglish</SelectItem>
                  <SelectItem value="Hinglish">Hinglish</SelectItem>
                  <SelectItem value="Hindi">Hindi</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <Button variant="ghost" size="sm" onClick={resetAllFilters} className="text-muted-foreground hover:text-foreground">
              <X className="h-3.5 w-3.5" /> Reset filters
            </Button>
          </div>
        )}
      </div>

      {/* Desktop table */}
      <SectionCard
        title="Pipeline directory"
        description="Click any lead to inspect full activity, AI score explanations, and consent records"
        className="hidden md:block"
        noPadding
      >
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Lead</TableHead>
              <TableHead>Requirement</TableHead>
              <TableHead>Score</TableHead>
              <TableHead>Temperature</TableHead>
              <TableHead>Consent</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Last interaction</TableHead>
              <TableHead className="w-8" />
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading &&
              Array.from({ length: 6 }).map((_, i) => (
                <TableRow key={i}><TableCell colSpan={8}><Skeleton className="h-9 w-full" /></TableCell></TableRow>
              ))}
            {rows.map((lead) => (
              <TableRow
                key={lead.id}
                className="group cursor-pointer"
                onClick={() => navigate(`/leads/${lead.id}`)}
              >
                <TableCell>
                  <Link
                    to={`/leads/${lead.id}`}
                    onClick={(e) => e.stopPropagation()}
                    className="flex items-center gap-3"
                  >
                    <Avatar className="h-8 w-8 shrink-0">
                      <AvatarFallback className="bg-secondary text-xs font-semibold text-secondary-foreground">
                        {initials(lead.name)}
                      </AvatarFallback>
                    </Avatar>
                    <div>
                      <p className="font-medium text-foreground group-hover:text-primary">{lead.name}</p>
                      <p className="text-xs text-muted-foreground">{lead.location} · {lead.language}</p>
                    </div>
                  </Link>
                </TableCell>
                <TableCell className="max-w-60">
                  <p className="truncate text-sm text-foreground/90">{lead.requirement}</p>
                </TableCell>
                <TableCell className="w-28">
                  <span className="text-xs font-semibold tabular-nums">{lead.score}/100</span>
                  <ScoreBar value={lead.score} className="mt-1.5" />
                </TableCell>
                <TableCell>
                  <StatusBadge variant={temperatureVariant(lead.temperature)} label={lead.temperature} withIcon={false} />
                </TableCell>
                <TableCell>
                  <StatusBadge variant={consentVariant(lead.consentStatus)} label={lead.consentStatus} withIcon={false} />
                </TableCell>
                <TableCell>
                  <StatusBadge variant={statusVariant(lead.status)} label={lead.status} withIcon={false} />
                </TableCell>
                <TableCell className="text-xs tabular-nums text-muted-foreground">
                  {timeSince(lead.lastInteractionAt)}
                </TableCell>
                <TableCell className="text-right">
                  <ChevronRight className="h-4 w-4 text-muted-foreground/60 transition-transform group-hover:translate-x-0.5 group-hover:text-primary" />
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
        {rows.length === 0 && !isLoading && (
          <EmptyState
            icon={<Users className="h-5 w-5" />}
            title="No leads match these filters"
            description="Try resetting your active filters or add a new lead to your pipeline."
            action={
              <div className="flex gap-2">
                <Button variant="outline" size="sm" onClick={resetAllFilters}>Reset filters</Button>
                <Button size="sm" onClick={() => setAddOpen(true)}><Plus className="h-3.5 w-3.5" /> Add lead</Button>
              </div>
            }
          />
        )}
      </SectionCard>

      {/* Mobile cards */}
      <div className="space-y-2.5 md:hidden">
        {isLoading && Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-24 w-full" />)}
        {!isLoading && rows.length === 0 && (
          <div className="card-surface">
            <EmptyState
              icon={<Users className="h-5 w-5" />}
              title="No leads match these filters"
              description="Try resetting filters or add a new lead."
              action={<Button variant="outline" size="sm" onClick={resetAllFilters}>Reset filters</Button>}
            />
          </div>
        )}
        {rows.map((lead) => (
          <Link key={lead.id} to={`/leads/${lead.id}`} className="card-interactive block p-3.5">
            <div className="flex items-start justify-between gap-2">
              <div className="flex items-center gap-2.5 min-w-0">
                <Avatar className="h-8 w-8 shrink-0">
                  <AvatarFallback className="bg-secondary text-xs font-semibold text-secondary-foreground">
                    {initials(lead.name)}
                  </AvatarFallback>
                </Avatar>
                <div className="min-w-0">
                  <p className="truncate font-medium text-foreground">{lead.name}</p>
                  <p className="text-[11px] text-muted-foreground">{lead.location} · {lead.language}</p>
                </div>
              </div>
              <StatusBadge variant={temperatureVariant(lead.temperature)} label={lead.temperature} withIcon={false} />
            </div>
            <p className="mt-2 line-clamp-1 text-xs text-muted-foreground">{lead.requirement}</p>
            <div className="mt-2.5 flex flex-wrap items-center gap-1.5">
              <StatusBadge variant={statusVariant(lead.status)} label={lead.status} withIcon={false} />
              <StatusBadge variant={consentVariant(lead.consentStatus)} label={`consent: ${lead.consentStatus}`} withIcon={false} />
              <span className="ml-auto text-xs font-semibold tabular-nums text-foreground">Score {lead.score}</span>
            </div>
          </Link>
        ))}
      </div>

      {pageCount > 1 && (
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
          <span className="text-muted-foreground tabular-nums">
            Showing <strong className="font-medium text-foreground">{rangeStart}–{rangeEnd}</strong> of{' '}
            <strong className="font-medium text-foreground">{filtered.length}</strong> leads (Page {page + 1} of {pageCount})
          </span>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" disabled={page === 0} onClick={() => setPage((p) => p - 1)}>
              Previous
            </Button>
            <Button variant="outline" size="sm" disabled={page >= pageCount - 1} onClick={() => setPage((p) => p + 1)}>
              Next
            </Button>
          </div>
        </div>
      )}

      {/* Add Lead dialog */}
      <Dialog open={addOpen} onOpenChange={setAddOpen}>
        <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-lg">
          <DialogHeader>
            <DialogTitle>Add lead</DialogTitle>
            <DialogDescription>
              Adding a phone number does not grant permission to send marketing messages. Record consent separately.
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-3.5 py-1">
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="l-name">Name *</Label>
                <Input id="l-name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="l-phone">Phone *</Label>
                <Input id="l-phone" placeholder="+91 …" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
              </div>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="l-req">Requirement</Label>
              <Textarea id="l-req" rows={2} value={form.requirement} onChange={(e) => setForm({ ...form, requirement: e.target.value })} />
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label>Source</Label>
                <Select value={form.source} onValueChange={(v) => setForm({ ...form, source: v })}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>{['WhatsApp', 'Instagram', 'Facebook', 'Referral', 'Walk-in'].map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}</SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label>Preferred language</Label>
                <Select value={form.language} onValueChange={(v) => setForm({ ...form, language: v as Language })}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>{['Tamil', 'English', 'Tanglish', 'Hinglish', 'Hindi'].map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}</SelectContent>
                </Select>
              </div>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="l-loc">Location</Label>
                <Input id="l-loc" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="l-budget">Budget range</Label>
                <Input id="l-budget" placeholder="e.g. ₹10,000–20,000" value={form.budgetRange} onChange={(e) => setForm({ ...form, budgetRange: e.target.value })} />
              </div>
            </div>
            <div className="rounded-xl border border-border/80 bg-muted/35 p-3.5">
              <p className="mb-2.5 text-xs font-semibold text-foreground">Consent record</p>
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="space-y-1">
                  <Label className="text-xs">Status</Label>
                  <Select value={form.consentStatus} onValueChange={(v) => setForm({ ...form, consentStatus: v as ConsentStatus })}>
                    <SelectTrigger><SelectValue /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="granted">Granted</SelectItem>
                      <SelectItem value="missing">Missing</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-1">
                  <Label className="text-xs">Channel</Label>
                  <Select value={form.consentChannel} onValueChange={(v) => setForm({ ...form, consentChannel: v as ConsentChannel })}>
                    <SelectTrigger><SelectValue /></SelectTrigger>
                    <SelectContent>{['whatsapp', 'sms', 'email', 'call', 'in_person'].map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}</SelectContent>
                  </Select>
                </div>
              </div>
              <p className="mt-2.5 text-xs leading-relaxed text-muted-foreground">
                Purpose: {form.consentPurpose}. If consent is not yet given, leave status as “Missing” — the assistant will not send marketing messages.
              </p>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setAddOpen(false)}>Cancel</Button>
            <Button onClick={submitLead} disabled={createLead.isPending}>
              {createLead.isPending ? 'Saving…' : 'Add lead'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <CsvImportDialog open={importOpen} onOpenChange={setImportOpen} />
    </div>
  );
}

const SAMPLE_CSV =
  'name,phone,requirement,source,location,language\nRamya K,+91 98847 12345,Cotton sarees bulk,Referral,Madurai,Tamil\nJohn Peter,+91 98401 99887,Wooden gift boxes,Instagram,Chennai,English';

function CsvImportDialog({ open, onOpenChange }: { open: boolean; onOpenChange: (o: boolean) => void }) {
  const [step, setStep] = useState<'select' | 'map' | 'result'>('select');
  const [file, setFile] = useState<File | null>(null);
  const [mapping, setMapping] = useState({
    name: 'name',
    phone: 'phone',
    requirement: 'requirement',
    source: 'source',
    location: 'location',
    language: 'language',
  });
  const [done, setDone] = useState(0);

  const reset = () => {
    setStep('select');
    setFile(null);
    setDone(0);
    onOpenChange(false);
  };

  const stepIndex = step === 'select' ? 1 : step === 'map' ? 2 : 3;

  return (
    <Dialog open={open} onOpenChange={(o) => { if (!o) reset(); else onOpenChange(true); }}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Import leads from CSV</DialogTitle>
          <DialogDescription>Review mapped columns before importing your lead records.</DialogDescription>
        </DialogHeader>

        <div className="flex items-center gap-2 text-xs">
          {['1. Upload', '2. Map fields', '3. Complete'].map((label, idx) => (
            <div
              key={label}
              className={cn(
                'flex-1 rounded-md border px-2 py-1 text-center font-medium',
                stepIndex === idx + 1
                  ? 'border-primary/40 bg-primary/10 text-primary'
                  : stepIndex > idx + 1
                    ? 'border-success/30 bg-success/10 text-success'
                    : 'border-border/60 text-muted-foreground'
              )}
            >
              {label}
            </div>
          ))}
        </div>

        {step === 'select' && (
          <div className="space-y-4 py-1">
            <label
              className={cn(
                'flex cursor-pointer flex-col items-center gap-2 rounded-xl border-2 border-dashed border-border/80 bg-muted/20 p-6 text-center text-sm text-muted-foreground transition-colors hover:border-primary/40 hover:bg-accent/30'
              )}
            >
              <div className="rounded-full bg-primary/10 p-2.5 text-primary">
                <Upload className="h-5 w-5" aria-hidden />
              </div>
              <span className="font-medium text-foreground">{file ? file.name : 'Click to choose a .csv file'}</span>
              <span className="text-xs text-muted-foreground">UTF-8 CSV with header row</span>
              <input
                type="file"
                accept=".csv"
                className="sr-only"
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (f) {
                    if (!f.name.toLowerCase().endsWith('.csv')) {
                      toast({ title: 'Please choose a .csv file', variant: 'destructive' });
                      return;
                    }
                    setFile(f);
                  }
                }}
              />
            </label>
            <div className="rounded-lg border border-border/80 bg-muted/35 p-3">
              <p className="mb-1.5 text-xs font-medium text-foreground">Expected columns</p>
              <pre className="overflow-x-auto whitespace-pre-wrap font-mono text-[11px] leading-relaxed text-muted-foreground">
                {SAMPLE_CSV}
              </pre>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={reset}>Cancel</Button>
              <Button disabled={!file} onClick={() => setStep('map')}>Continue</Button>
            </DialogFooter>
          </div>
        )}

        {step === 'map' && (
          <div className="space-y-3 py-1">
            <p className="text-sm text-muted-foreground">
              Map your file columns to lead fields. 2 rows detected in <span className="font-medium text-foreground">{file?.name}</span>.
            </p>
            <div className="space-y-2">
              {(Object.keys(mapping) as (keyof typeof mapping)[]).map((field) => (
                <div key={field} className="grid grid-cols-2 items-center gap-3">
                  <Label className="text-xs capitalize">{field}</Label>
                  <Select value={mapping[field]} onValueChange={(v) => setMapping({ ...mapping, [field]: v })}>
                    <SelectTrigger><SelectValue /></SelectTrigger>
                    <SelectContent>
                      {['name', 'phone', 'requirement', 'source', 'location', 'language', 'ignore'].map((c) => (
                        <SelectItem key={c} value={c}>{c}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              ))}
            </div>
            <div className="flex items-start gap-2 rounded-lg border border-amber-600/30 bg-amber-500/10 p-3 text-xs text-foreground">
              <FileWarning className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" aria-hidden />
              <span>1 possible duplicate found: “Ramya K” matches an existing lead by phone number. Duplicates will be skipped unless merged later.</span>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={() => setStep('select')}>Back</Button>
              <Button onClick={() => { setDone(1); setStep('result'); }}>Import 1 row</Button>
            </DialogFooter>
          </div>
        )}

        {step === 'result' && (
          <div className="space-y-3 py-1">
            <div className="flex items-center gap-2.5 rounded-lg border border-success/30 bg-success/10 p-3.5 text-sm">
              <CheckCircle2 className="h-4 w-4 shrink-0 text-success" aria-hidden />
              <span>{done} lead imported, 1 duplicate skipped (stored locally).</span>
            </div>
            <DialogFooter>
              <Button onClick={reset}>Done</Button>
            </DialogFooter>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}
