import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Copy, FlaskConical, Info, Link2, ShieldCheck, Store, Tag, Wallet } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Skeleton } from '@/components/ui/skeleton';
import { EmptyState, PageHeader, SectionCard, StatCard } from '@/components/shared/PageParts';
import { StatusBadge, statusVariant } from '@/components/shared/StatusBadge';
import { useCampaign } from '@/hooks/useApi';
import { formatDate, formatINR } from '@/lib/format';
import { toast } from '@/hooks/use-toast';

export default function CampaignDetail() {
  const { campaignId } = useParams();
  const { data: campaign, isLoading } = useCampaign(campaignId);

  if (isLoading) return <Skeleton className="h-64 w-full" />;
  if (!campaign) {
    return (
      <div className="card-surface py-12">
        <EmptyState
          title="Campaign not found"
          description="The requested campaign does not exist or may have been removed."
          action={
            <Button asChild variant="outline">
              <Link to="/campaigns"><ArrowLeft className="h-4 w-4" /> Back to campaigns</Link>
            </Button>
          }
        />
      </div>
    );
  }

  const budgetPct = campaign.budget > 0 ? Math.min(100, Math.round((campaign.spend / campaign.budget) * 100)) : 0;
  const treatmentCount = Math.round(campaign.eligible * (1 - campaign.holdoutPct / 100));
  const holdoutCount = Math.max(0, campaign.eligible - treatmentCount);

  const copyValue = async (value: string, label: string) => {
    try {
      await navigator.clipboard.writeText(value);
      toast({ title: `${label} copied`, description: value });
    } catch {
      toast({ title: label, description: value });
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title={campaign.name}
        description={`${campaign.objective.replace('_', ' ')} · ${formatDate(campaign.startDate)} – ${formatDate(campaign.endDate)} · ${campaign.language}`}
        badge={<StatusBadge variant={statusVariant(campaign.status)} label={campaign.status} />}
        actions={
          <Button asChild variant="outline" size="sm">
            <Link to="/campaigns"><ArrowLeft className="h-3.5 w-3.5" /> All campaigns</Link>
          </Button>
        }
      />

      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-4">
        <StatCard
          label="Eligible consented audience"
          value={String(campaign.eligible)}
          hint={`${campaign.blocked + campaign.missingConsent} excluded by consent`}
          icon={<ShieldCheck className="h-3.5 w-3.5" />}
          tone="success"
        />
        <StatCard
          label="Budget used"
          value={`${formatINR(campaign.spend)} / ${formatINR(campaign.budget)}`}
          hint={`${budgetPct}% utilized`}
          icon={<Wallet className="h-3.5 w-3.5" />}
          tone="primary"
        />
        <StatCard
          label="Attributed conversions"
          value={String(campaign.attributedConversions)}
          hint="Direct clicks/coupons (not causal lift)"
          icon={<Link2 className="h-3.5 w-3.5" />}
        />
        <StatCard
          label="Offline conversions"
          value={String(campaign.offlineConversions)}
          hint="Store / UPI / coupon verified"
          icon={<Store className="h-3.5 w-3.5" />}
          tone="warning"
        />
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <SectionCard title="Treatment vs Holdout Split" description={`Reproducible ${campaign.holdoutPct}% holdout control design`}>
          <div className="space-y-4 text-sm">
            <div className="rounded-xl border border-border/75 bg-muted/20 p-3.5">
              <div className="mb-1.5 flex justify-between text-xs">
                <span className="font-medium text-foreground">Treatment group ({treatmentCount} contacts)</span>
                <span className="font-semibold tabular-nums text-primary">{campaign.treatmentConversions} conversions</span>
              </div>
              <Progress value={100 - campaign.holdoutPct} className="h-2.5" />
            </div>
            <div className="rounded-xl border border-border/75 bg-muted/20 p-3.5">
              <div className="mb-1.5 flex justify-between text-xs">
                <span className="font-medium text-foreground">Holdout control ({holdoutCount} contacts)</span>
                <span className="font-semibold tabular-nums text-muted-foreground">{campaign.holdoutConversions} conversions</span>
              </div>
              <Progress value={campaign.holdoutPct} className="h-2.5 [&>div]:bg-muted-foreground/60" />
            </div>
          </div>
        </SectionCard>

        <SectionCard title="Estimated Incremental Lift" description="Causal comparison against randomized holdout">
          {campaign.measurementStatus === 'sufficient' && campaign.liftEstimatePct !== null && campaign.liftCI ? (
            <div className="space-y-3 text-sm">
              <div className="flex items-center gap-2.5 rounded-xl border border-success/25 bg-success/10 p-3.5">
                <FlaskConical className="h-5 w-5 text-primary shrink-0" />
                <div>
                  <span className="text-xl font-semibold tabular-nums text-success">+{campaign.liftEstimatePct}% estimated incremental lift</span>
                  <p className="mt-0.5 text-xs text-muted-foreground">
                    95% Confidence Interval: <strong className="text-foreground">[{campaign.liftCI[0]}%, {campaign.liftCI[1]}%]</strong>
                  </p>
                </div>
              </div>
              <p className="text-xs leading-relaxed text-muted-foreground">
                Ordinary attributed conversions ({campaign.attributedConversions}) reflect direct tracking matches and are kept distinct from randomized incremental lift.
              </p>
            </div>
          ) : (
            <div className="flex items-start gap-2.5 rounded-xl border border-amber-600/30 bg-amber-500/10 p-3.5 text-xs leading-relaxed text-foreground">
              <Info className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" />
              <span>Not enough holdout conversion evidence yet to estimate reliable incremental lift. Attributed counts are shown separately.</span>
            </div>
          )}
        </SectionCard>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <SectionCard title="Message Variants & Claim Verification">
          <div className="space-y-3">
            {campaign.variants.map((v) => (
              <div key={v.id} className="rounded-xl border border-border/80 bg-muted/20 p-3.5 text-sm space-y-2.5">
                <p className="leading-relaxed text-foreground">{v.text}</p>
                <StatusBadge variant={v.claimStatus === 'verified' ? 'success' : 'warning'} label={`Claim check: ${v.claimStatus}`} />
              </div>
            ))}
          </div>
        </SectionCard>

        <SectionCard title="Tracked Links & Coupon Codes">
          <div className="space-y-2.5 text-xs">
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-border/80 bg-muted/20 p-3.5">
              <span className="flex items-center gap-2 font-mono font-medium text-foreground">
                <Tag className="h-3.5 w-3.5 text-primary" /> GM-{campaign.id.toUpperCase()}
              </span>
              <div className="flex items-center gap-2">
                <Badge variant="outline">Offline POS & WhatsApp</Badge>
                <Button
                  size="sm"
                  variant="ghost"
                  className="h-7 px-2"
                  onClick={() => copyValue(`GM-${campaign.id.toUpperCase()}`, 'Coupon code')}
                  aria-label="Copy coupon code"
                >
                  <Copy className="h-3.5 w-3.5" />
                </Button>
              </div>
            </div>
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-border/80 bg-muted/20 p-3.5">
              <span className="font-mono font-medium text-foreground truncate">
                wa.me/demo?text=GM_{campaign.id}
              </span>
              <div className="flex items-center gap-2">
                <Badge variant="outline">Tracked attribution</Badge>
                <Button
                  size="sm"
                  variant="ghost"
                  className="h-7 px-2"
                  onClick={() => copyValue(`wa.me/demo?text=GM_${campaign.id}`, 'Tracking link')}
                  aria-label="Copy tracking link"
                >
                  <Copy className="h-3.5 w-3.5" />
                </Button>
              </div>
            </div>
          </div>
        </SectionCard>
      </div>
    </div>
  );
}
