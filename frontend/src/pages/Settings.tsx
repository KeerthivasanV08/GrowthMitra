import { useEffect, useState } from 'react';
import { Save, Server, ShieldCheck } from 'lucide-react';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { Switch } from '@/components/ui/switch';
import { PageHeader, SectionCard, ApiErrorAlert } from '@/components/shared/PageParts';
import { UI_LANGUAGES, useApp } from '@/context/AppContext';
import { useSettings, useUpdateSettings } from '@/hooks/useApi';
import { initials } from '@/lib/format';
import { authService } from '@/services';
import { API_BASE_URL, authTokenStorage, DATA_MODE } from '@/services/apiClient';
import { toast } from '@/hooks/use-toast';

export default function Settings() {
  const { lang, setLang } = useApp();
  const { data, isLoading, isError, error, refetch } = useSettings();
  const updateSettings = useUpdateSettings();
  const [loginEmail, setLoginEmail] = useState('lakshmi@ananyahandicrafts.example');
  const [loginPass, setLoginPass] = useState('growthmitra-demo-pass');
  const [hasToken, setHasToken] = useState(Boolean(authTokenStorage.get()));

  const [bizName, setBizName] = useState('');
  const [ownerName, setOwnerName] = useState('');
  const [location, setLocation] = useState('');
  const [quietStart, setQuietStart] = useState('21:00');
  const [quietEnd, setQuietEnd] = useState('08:00');
  const [weeklyCap, setWeeklyCap] = useState(3);
  const [requireApproval, setRequireApproval] = useState(true);
  const [notifyEnquiry, setNotifyEnquiry] = useState(true);
  const [notifyWithdraw, setNotifyWithdraw] = useState(true);
  const [notifyWeekly, setNotifyWeekly] = useState(true);

  useEffect(() => {
    if (!data) return;
    setBizName(data.business.name);
    setOwnerName(data.business.ownerName);
    setLocation(data.business.location);
    setQuietStart(data.settings.quietHoursStart);
    setQuietEnd(data.settings.quietHoursEnd);
    setWeeklyCap(data.settings.weeklyFrequencyCap);
    setRequireApproval(data.settings.requireOwnerApprovalFirstTime);
    setNotifyEnquiry(data.settings.notifyNewEnquiry);
    setNotifyWithdraw(data.settings.notifyConsentWithdrawal);
    setNotifyWeekly(data.settings.notifyWeeklySummary);
  }, [data]);

  const handleSave = () => {
    updateSettings.mutate(
      {
        business: { name: bizName, ownerName, location },
        settings: {
          quietHoursStart: quietStart,
          quietHoursEnd: quietEnd,
          weeklyFrequencyCap: Number(weeklyCap),
          requireOwnerApprovalFirstTime: requireApproval,
          notifyNewEnquiry: notifyEnquiry,
          notifyConsentWithdrawal: notifyWithdraw,
          notifyWeeklySummary: notifyWeekly,
        },
      },
      {
        onSuccess: () => toast({ title: 'Settings saved', description: 'Workspace preferences & compliance limits updated.' }),
      }
    );
  };

  if (isLoading) return <Skeleton className="h-64 w-full" />;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Settings"
        description="Manage business profile, team roles, quiet hours, follow-up limits, and backend connection status."
        actions={
          <Button onClick={handleSave} disabled={updateSettings.isPending}>
            <Save className="h-4 w-4" /> Save settings
          </Button>
        }
      />
      {isError && <ApiErrorAlert error={error} onRetry={() => refetch()} />}

      <div className="grid gap-6 lg:grid-cols-2">
        <SectionCard title="Business & profile">
          <div className="space-y-3.5">
            <div className="space-y-1.5"><Label>Business name</Label><Input value={bizName} onChange={(e) => setBizName(e.target.value)} /></div>
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1.5"><Label>Owner name</Label><Input value={ownerName} onChange={(e) => setOwnerName(e.target.value)} /></div>
              <div className="space-y-1.5"><Label>Location</Label><Input value={location} onChange={(e) => setLocation(e.target.value)} /></div>
            </div>
            <div className="space-y-1.5">
              <Label>Interface language</Label>
              <Select value={lang} onValueChange={(v) => setLang(v as typeof lang)}>
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  {UI_LANGUAGES.map((l) => <SelectItem key={l.value} value={l.value}>{l.native} ({l.label})</SelectItem>)}
                </SelectContent>
              </Select>
            </div>
          </div>
        </SectionCard>

        <SectionCard title="Quiet hours & frequency caps" description="Deterministic guardrails enforced before any automated follow-up">
          <div className="space-y-3.5">
            <div className="grid gap-3 sm:grid-cols-3">
              <div className="space-y-1.5"><Label>Quiet hours start</Label><Input type="time" value={quietStart} onChange={(e) => setQuietStart(e.target.value)} /></div>
              <div className="space-y-1.5"><Label>Quiet hours end</Label><Input type="time" value={quietEnd} onChange={(e) => setQuietEnd(e.target.value)} /></div>
              <div className="space-y-1.5"><Label>Weekly cap / contact</Label><Input type="number" min={1} max={7} value={weeklyCap} onChange={(e) => setWeeklyCap(Number(e.target.value))} /></div>
            </div>
            <div className="flex items-center justify-between gap-3 rounded-xl border border-border/80 bg-muted/20 p-3.5 text-sm">
              <div>
                <p className="font-medium flex items-center gap-1.5 text-foreground">
                  <ShieldCheck className="h-4 w-4 text-success shrink-0" /> Require owner approval for first-time messages
                </p>
                <p className="mt-0.5 text-xs text-muted-foreground">Recommended for MVP safety and tone verification.</p>
              </div>
              <Switch checked={requireApproval} onCheckedChange={setRequireApproval} />
            </div>
          </div>
        </SectionCard>

        <SectionCard title="Notification preferences">
          <div className="space-y-2.5 text-sm">
            <div className="flex items-center justify-between rounded-xl border border-border/75 bg-muted/15 px-3.5 py-2.5">
              <span>New enquiry alerts</span>
              <Switch checked={notifyEnquiry} onCheckedChange={setNotifyEnquiry} />
            </div>
            <div className="flex items-center justify-between rounded-xl border border-border/75 bg-muted/15 px-3.5 py-2.5">
              <span>Consent withdrawal & opt-out alerts</span>
              <Switch checked={notifyWithdraw} onCheckedChange={setNotifyWithdraw} />
            </div>
            <div className="flex items-center justify-between rounded-xl border border-border/75 bg-muted/15 px-3.5 py-2.5">
              <span>Weekly growth review summary</span>
              <Switch checked={notifyWeekly} onCheckedChange={setNotifyWeekly} />
            </div>
          </div>
        </SectionCard>

        <SectionCard title="Backend API & Authentication">
          <div className="space-y-3.5 text-sm">
            <div className="flex items-center justify-between gap-3 rounded-xl border border-border/80 bg-muted/20 p-3.5">
              <div className="flex items-center gap-2.5">
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary">
                  <Server className="h-4 w-4" />
                </div>
                <div>
                  <p className="font-medium text-foreground">Current mode</p>
                  <p className="text-xs text-muted-foreground">
                    {DATA_MODE === 'demo' ? 'Using local Ananya Handicrafts workspace records.' : `Connected to ${API_BASE_URL}`}
                  </p>
                </div>
              </div>
              <Badge variant={DATA_MODE === 'demo' ? 'warning' : 'success'}>
                {DATA_MODE === 'demo' ? 'Workspace data' : 'Live API'}
              </Badge>
            </div>
            {data?.integrations && (
              <div className="flex flex-wrap gap-1.5 text-xs">
                <Badge variant="outline">LLM: {data.integrations.llmProvider} ({data.integrations.llmConfigured ? 'configured' : 'template fallback'})</Badge>
                <Badge variant="outline">WhatsApp: {data.integrations.whatsappConfigured ? 'connected' : 'sandbox only'}</Badge>
                <Badge variant="outline">Neo4j: {data.integrations.neo4jConfigured ? 'configured' : 'SQL/NetworkX fallback'}</Badge>
              </div>
            )}
            <div className="grid gap-2.5 sm:grid-cols-2 pt-1">
              <Input value={loginEmail} onChange={(e) => setLoginEmail(e.target.value)} placeholder="Email" aria-label="Auth email" />
              <Input type="password" value={loginPass} onChange={(e) => setLoginPass(e.target.value)} placeholder="Password" aria-label="Auth password" />
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <Button
                size="sm"
                variant="outline"
                onClick={async () => {
                  try {
                    await authService.login(loginEmail, loginPass);
                    setHasToken(true);
                    toast({ title: 'Authenticated', description: 'Bearer JWT stored for API requests.' });
                    refetch();
                  } catch (err) {
                    toast({ title: 'Sign in failed', description: err instanceof Error ? err.message : 'Error', variant: 'destructive' });
                  }
                }}
              >
                Sign in (JWT)
              </Button>
              {hasToken && (
                <Button size="sm" variant="ghost" onClick={() => { authService.logout(); setHasToken(false); toast({ title: 'Signed out' }); }}>
                  Sign out
                </Button>
              )}
              <span className="text-xs text-muted-foreground">{hasToken ? 'Token active' : 'No JWT stored'}</span>
            </div>
          </div>
        </SectionCard>
      </div>

      <SectionCard title="Team members & roles">
        <div className="grid gap-3.5 sm:grid-cols-3 text-xs">
          {(data?.settings.teamMembers ?? []).map((tm) => (
            <div key={tm.id} className="flex items-start gap-3 rounded-xl border border-border/80 bg-muted/20 p-3.5">
              <Avatar className="h-9 w-9 shrink-0">
                <AvatarFallback className="bg-primary/10 text-xs font-semibold text-primary">
                  {initials(tm.name)}
                </AvatarFallback>
              </Avatar>
              <div className="min-w-0 flex-1 space-y-1">
                <p className="truncate font-semibold text-sm text-foreground">{tm.name}</p>
                <p className="truncate text-muted-foreground">{tm.email}</p>
                <Badge variant="outline">{tm.role}</Badge>
              </div>
            </div>
          ))}
        </div>
      </SectionCard>
    </div>
  );
}
