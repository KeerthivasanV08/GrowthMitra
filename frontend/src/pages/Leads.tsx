import { useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { toast } from '@/hooks/use-toast';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from '@/components/ui/table';
import {
  Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle,
} from '@/components/ui/dialog';
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from '@/components/ui/select';
import { Textarea } from '@/components/ui/textarea';
import { PageHeader } from '@/components/shared/PageParts';
import { StatusBadge, consentVariant, temperatureVariant, statusVariant, ScoreBar } from '@/components/shared/StatusBadge';
import { useLeads, useCreateLead } from '@/hooks/useApi';
import { timeSince, initials } from '@/lib/format';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Filter, Plus, Search, Upload, X, FileWarning, CheckCircle2 } from 'lucide-react';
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
  name: '', phone: '', source: 'WhatsApp', requirement: '', budgetRange: '',
  location: '', language: 'Tamil' as Language, consentStatus: 'missing' as ConsentStatus,
  consentChannel: 'whatsapp' as ConsentChannel, consentPurpose: 'Marketing offers', notes: '',
};

export default function Leads() {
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

  const submitLead = () => {
    if (!form.name.trim() || !form.phone.trim()) {
      toast({ title: 'Name and phone are required', variant: 'destructive' });
      return;
    }
    createLead.mutate(
      { ...form },
      {
        onSuccess: () => {
          toast({ title: 'Lead added', description: `${form.name} was added to your pipeline (demo).` });
          setAddOpen(false);
          setForm(emptyForm);
        },
      }
    );
  };

  return (
    <div>
      <PageHeader
        title="Leads"
        description={`${filtered.length} leads in your pipeline`}
        actions={
          <>
            <Button variant="outline" onClick={() => setImportOpen(true)}><Upload className="mr-2 h-4 w-4" /> Import CSV</Button>
            <Button onClick={() => setAddOpen(true)}><Plus className="mr-2 h-4 w-4" /> Add Lead</Button>
          </>
        }
      />

      <div className="mb-4 flex flex-wrap items-center gap-2">
        <div className="relative min-w-0 flex-1 sm:max-w-xs">
          <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" aria-hidden />
          <Input
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(0); }}
            placeholder="Search name, requirement, location…"
            className="pl-8"
            aria-label="Search leads"
          />
        </div>
        <Button variant={showFilters ? 'secondary' : 'outline'} onClick={() => setShowFilters((s) => !s)}>
          <Filter className="mr-2 h-4 w-4" /> Filters
          {activeFilterCount > 0 && <Badge variant="secondary" className="ml-2">{activeFilterCount}</Badge>}
        </Button>
        <div className="hidden gap-1 md:flex">
          {STATUS_TABS.map((t) => (
            <Button key={t.value} size="sm" variant={status === t.value ? 'secondary' : 'ghost'} onClick={() => { setStatus(t.value); setPage(0); }}>
              {t.label}
            </Button>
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
        <div className="mb-4 flex flex-wrap items-end gap-3 rounded-lg border bg-card p-3">
          <div>
            <Label className="mb-1 block text-xs">Temperature</Label>
            <Select value={temperature} onValueChange={setTemperature}>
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
            <Label className="mb-1 block text-xs">Consent status</Label>
            <Select value={consentFilter} onValueChange={setConsentFilter}>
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
            <Label className="mb-1 block text-xs">Language</Label>
            <Select value={language} onValueChange={setLanguage}>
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
          <Button variant="ghost" size="sm" onClick={() => { setTemperature('all'); setConsentFilter('all'); setLanguage('all'); setSearch(''); }}>
            <X className="mr-1 h-3.5 w-3.5" /> Reset filters
          </Button>
        </div>
      )}

      {/* Desktop table */}
      <div className="card-surface hidden overflow-x-auto md:block">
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
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading &&
              Array.from({ length: 6 }).map((_, i) => (
                <TableRow key={i}><TableCell colSpan={7}><Skeleton className="h-8 w-full" /></TableCell></TableRow>
              ))}
            {rows.map((lead) => (
              <TableRow key={lead.id} className="cursor-pointer">
                <TableCell>
                  <Link to={`/leads/${lead.id}`} className="flex items-center gap-2 hover:underline">
                    <Avatar className="h-7 w-7"><AvatarFallback className="text-[10px]">{initials(lead.name)}</AvatarFallback></Avatar>
                    <div>
                      <p className="font-medium">{lead.name}</p>
                      <p className="text-xs text-muted-foreground">{lead.location} · {lead.language}</p>
                    </div>
                  </Link>
                </TableCell>
                <TableCell className="max-w-56"><p className="truncate text-sm">{lead.requirement}</p></TableCell>
                <TableCell className="w-28">
                  <span className="text-sm font-medium tabular-nums">{lead.score}</span>
                  <ScoreBar value={lead.score} className="mt-1" />
                </TableCell>
                <TableCell><StatusBadge variant={temperatureVariant(lead.temperature)} label={lead.temperature} withIcon={false} /></TableCell>
                <TableCell><StatusBadge variant={consentVariant(lead.consentStatus)} label={lead.consentStatus} withIcon={false} /></TableCell>
                <TableCell><StatusBadge variant={statusVariant(lead.status)} label={lead.status} withIcon={false} /></TableCell>
                <TableCell className="text-xs text-muted-foreground">{timeSince(lead.lastInteractionAt)}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
        {rows.length === 0 && !isLoading && (
          <p className="p-8 text-center text-sm text-muted-foreground">No leads match these filters. Try resetting the filters or add a new lead.</p>
        )}
      </div>

      {/* Mobile cards */}
      <div className="space-y-2 md:hidden">
        {rows.map((lead) => (
          <Link key={lead.id} to={`/leads/${lead.id}`} className="card-surface block p-3">
            <div className="flex items-center justify-between">
              <p className="font-medium">{lead.name}</p>
              <StatusBadge variant={temperatureVariant(lead.temperature)} label={lead.temperature} withIcon={false} />
            </div>
            <p className="mt-0.5 line-clamp-1 text-xs text-muted-foreground">{lead.requirement}</p>
            <div className="mt-2 flex items-center gap-1.5">
              <StatusBadge variant={statusVariant(lead.status)} label={lead.status} withIcon={false} />
              <StatusBadge variant={consentVariant(lead.consentStatus)} label={`consent: ${lead.consentStatus}`} withIcon={false} />
              <span className="ml-auto text-xs text-muted-foreground">Score {lead.score}</span>
            </div>
          </Link>
        ))}
      </div>

      {pageCount > 1 && (
        <div className="mt-4 flex items-center justify-between text-sm">
          <span className="text-muted-foreground">Page {page + 1} of {pageCount}</span>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" disabled={page === 0} onClick={() => setPage((p) => p - 1)}>Previous</Button>
            <Button variant="outline" size="sm" disabled={page >= pageCount - 1} onClick={() => setPage((p) => p + 1)}>Next</Button>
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
          <div className="grid gap-3 py-2">
            <div className="grid grid-cols-2 gap-3">
              <div><Label htmlFor="l-name">Name *</Label><Input id="l-name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
              <div><Label htmlFor="l-phone">Phone *</Label><Input id="l-phone" placeholder="+91 …" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></div>
            </div>
            <div><Label htmlFor="l-req">Requirement</Label><Textarea id="l-req" rows={2} value={form.requirement} onChange={(e) => setForm({ ...form, requirement: e.target.value })} /></div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <Label>Source</Label>
                <Select value={form.source} onValueChange={(v) => setForm({ ...form, source: v })}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>{['WhatsApp', 'Instagram', 'Facebook', 'Referral', 'Walk-in'].map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}</SelectContent>
                </Select>
              </div>
              <div>
                <Label>Preferred language</Label>
                <Select value={form.language} onValueChange={(v) => setForm({ ...form, language: v as Language })}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>{['Tamil', 'English', 'Tanglish', 'Hinglish', 'Hindi'].map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}</SelectContent>
                </Select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div><Label htmlFor="l-loc">Location</Label><Input id="l-loc" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} /></div>
              <div><Label htmlFor="l-budget">Budget range</Label><Input id="l-budget" placeholder="e.g. ₹10,000–20,000" value={form.budgetRange} onChange={(e) => setForm({ ...form, budgetRange: e.target.value })} /></div>
            </div>
            <div className="rounded-md border bg-muted/40 p-3">
              <p className="mb-2 text-xs font-medium">Consent</p>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <Label className="text-xs">Status</Label>
                  <Select value={form.consentStatus} onValueChange={(v) => setForm({ ...form, consentStatus: v as ConsentStatus })}>
                    <SelectTrigger><SelectValue /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="granted">Granted</SelectItem>
                      <SelectItem value="missing">Missing</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label className="text-xs">Channel</Label>
                  <Select value={form.consentChannel} onValueChange={(v) => setForm({ ...form, consentChannel: v as ConsentChannel })}>
                    <SelectTrigger><SelectValue /></SelectTrigger>
                    <SelectContent>{['whatsapp', 'sms', 'email', 'call', 'in_person'].map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}</SelectContent>
                  </Select>
                </div>
              </div>
              <p className="mt-2 text-xs text-muted-foreground">Purpose: {form.consentPurpose}. If consent is not yet given, leave status as “Missing” — the assistant will not send marketing messages.</p>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setAddOpen(false)}>Cancel</Button>
            <Button onClick={submitLead} disabled={createLead.isPending}>{createLead.isPending ? 'Saving…' : 'Add lead'}</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <CsvImportDialog open={importOpen} onOpenChange={setImportOpen} />
    </div>
  );
}


const SAMPLE_CSV = 'name,phone,requirement,source,location,language\nRamya K,+91 98847 12345,Cotton sarees bulk,Referral,Madurai,Tamil\nJohn Peter,+91 98401 99887,Wooden gift boxes,Instagram,Chennai,English';

function CsvImportDialog({ open, onOpenChange }: { open: boolean; onOpenChange: (o: boolean) => void }) {
  const [step, setStep] = useState<'select' | 'map' | 'result'>('select');
  const [file, setFile] = useState<File | null>(null);
  const [mapping, setMapping] = useState({ name: 'name', phone: 'phone', requirement: 'requirement', source: 'source', location: 'location', language: 'language' });
  const [done, setDone] = useState(0);

  const reset = () => { setStep('select'); setFile(null); setDone(0); onOpenChange(false); };

  return (
    <Dialog open={open} onOpenChange={(o) => { if (!o) reset(); else onOpenChange(true); }}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Import leads from CSV</DialogTitle>
          <DialogDescription>Demo processing — no rows are sent to a server in demo mode.</DialogDescription>
        </DialogHeader>

        {step === 'select' && (
          <div className="space-y-4 py-2">
            <label
              className={cn(
                'flex cursor-pointer flex-col items-center gap-2 rounded-lg border border-dashed p-6 text-center text-sm text-muted-foreground hover:bg-accent/40'
              )}
            >
              <Upload className="h-6 w-6" aria-hidden />
              <span>{file ? file.name : 'Click to choose a .csv file'}</span>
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
            <div className="rounded-md border bg-muted/40 p-3">
              <p className="mb-1 text-xs font-medium">Expected columns</p>
              <pre className="overflow-x-auto whitespace-pre-wrap text-[11px] leading-relaxed text-muted-foreground">{SAMPLE_CSV}</pre>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={reset}>Cancel</Button>
              <Button disabled={!file} onClick={() => setStep('map')}>Continue</Button>
            </DialogFooter>
          </div>
        )}

        {step === 'map' && (
          <div className="space-y-3 py-2">
            <p className="text-sm">Map your file columns to lead fields. 2 rows detected in <span className="font-medium">{file?.name}</span>.</p>
            {(Object.keys(mapping) as (keyof typeof mapping)[]).map((field) => (
              <div key={field} className="grid grid-cols-2 items-center gap-3">
                <Label className="text-xs capitalize">{field}</Label>
                <Select value={mapping[field]} onValueChange={(v) => setMapping({ ...mapping, [field]: v })}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>{['name', 'phone', 'requirement', 'source', 'location', 'language', 'ignore'].map((c) => <SelectItem key={c} value={c}>{c}</SelectItem>)}</SelectContent>
                </Select>
              </div>
            ))}
            <div className="flex items-start gap-2 rounded-md border border-warning/40 bg-warning/10 p-3 text-xs text-foreground">
              <FileWarning className="mt-0.5 h-4 w-4 shrink-0 text-warning" aria-hidden />
              <span>1 possible duplicate found: “Ramya K” matches an existing lead by phone number. Duplicates will be skipped unless merged later.</span>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={() => setStep('select')}>Back</Button>
              <Button onClick={() => { setDone(1); setStep('result'); }}>Import 1 row</Button>
            </DialogFooter>
          </div>
        )}

        {step === 'result' && (
          <div className="space-y-3 py-2">
            <div className="flex items-center gap-2 rounded-md border border-success/40 bg-success/10 p-3 text-sm">
              <CheckCircle2 className="h-4 w-4 text-success" aria-hidden />
              <span>{done} lead imported, 1 duplicate skipped (demo — data resets on reload).</span>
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

