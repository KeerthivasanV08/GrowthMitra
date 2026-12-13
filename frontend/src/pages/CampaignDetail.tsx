import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, FlaskConical, Info, Tag } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Skeleton } from '@/components/ui/skeleton';
import { PageHeader, SectionCard, StatCard } from '@/components/shared/PageParts';
import { StatusBadge, statusVariant } from '@/components/shared/StatusBadge';
import { useCampaign } from '@/hooks/useApi';
import { formatDate, formatINR } from '@/lib/format';

export default function CampaignDetail() {
  const { campaignId } = useParams();
  const { data: campaign, isLoading } = useCampaign(campaignId);

  if (isLoading) return <Skeleton className="h-64 w-full" />;
  if (!campaign) {
    return (
      <div className="space-y-4">
        <p className="text-sm text-muted-foreground">Campaign not found.</p>
        <Button asChild variant="outline"><Link to="/campaigns"><ArrowLeft className="mr-1.5 h-4 w-4" /> Back to campaigns</Link></Button>
      </div>
    );
  }

  const budgetPct = campaign.budget > 0 ? Math.min(100, Math.round((campaign.spend / campaign.budget) * 100)) : 0;
  const treatmentCount = Math.round(campaign.eligible * (1 - campaign.holdoutPct / 100));
  const holdoutCount = Math.max(0, campaign.eligible - treatmentCount);

  return (
    <div className="space-y-6">
      <PageHeader
        title={campaign.name}
        description={`${campaign.objective.replace('_', ' ')} · ${formatDate(campaign.startDate)} – ${formatDate(campaign.endDate)} · ${campaign.language}`}
        actions={
          <div className="flex items-center gap-2">
            <StatusBadge variant={statusVariant(campaign.status)} label={campaign.status} />
            <Button asChild variant="outline" size="sm">
              <Link to="/campaigns"><ArrowLeft className="mr-1.5 h-3.5 w-3.5" /> All campaigns</Link>
            </Button>
          </div>
        }
      />

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <StatCard label="Eligible consented audience" value={String(campaign.eligible)} hint={`${campaign.blocked + campaign.missingConsent} excluded by consent`} />
        <StatCard label="Budget used" value={`${formatINR(campaign.spend)} / ${formatINR(campaign.budget)}`} hint={`${budgetPct}% utilized`} />
        <StatCard label="Attributed conversions" value={String(campaign.attributedConversions)} hint="Direct clicks/coupons (not causal lift)" />
        <StatCard label="Offline conversions" value={String(campaign.offlineConversions)} hint="Store / UPI / coupon verified" />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <SectionCard title="Treatment vs Holdout Split" description={`Reproducible ${campaign.holdoutPct}% holdout control design`}>
          <div className="space-y-3 text-sm">
            <div>
              <div className="mb-1 flex justify-between text-xs">
                <span>Treatment group ({treatmentCount} contacts)</span>
                <span className="font-medium">{campaign.treatmentConversions} conversions</span>
              </div>
              <Progress value={100 - campaign.holdoutPct} className="h-2" />
            </div>
            <div>
              <div className="mb-1 flex justify-between text-xs">
                <span>Holdout control ({holdoutCount} contacts)</span>
                <span className="font-medium">{campaign.holdoutConversions} conversions</span>
              </div>
              <Progress value={campaign.holdoutPct} className="h-2" />
            </div>
          </div>
        </SectionCard>

        <SectionCard title="Estimated Incremental Lift" description="Causal comparison against randomized holdout">
          {campaign.measurementStatus === 'sufficient' && campaign.liftEstimatePct !== null && campaign.liftCI ? (
            <div className="space-y-2 text-sm">
              <div className="flex items-center gap-2">
                <FlaskConical className="h-4 w-4 text-primary" />
                <span className="text-lg font-semibold text-success">+{campaign.liftEstimatePct}% estimated incremental lift</span>
              </div>
              <p className="text-xs text-muted-foreground">
                95% Confidence Interval: <strong>[{campaign.liftCI[0]}%, {campaign.liftCI[1]}%]</strong>
              </p>
              <p className="text-xs text-muted-foreground">
                Ordinary attributed conversions ({campaign.attributedConversions}) reflect direct tracking matches and are kept distinct from randomized incremental lift.
              </p>
            </div>
          ) : (
            <div className="rounded-lg border border-warning/30 bg-warning/10 p-3 text-xs text-foreground flex gap-2">
              <Info className="h-4 w-4 shrink-0 text-warning" />
              <span>Not enough holdout conversion evidence yet to estimate reliable incremental lift. Attributed counts are shown separately.</span>
            </div>
          )}
        </SectionCard>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <SectionCard title="Message Variants & Claim Verification">
          <div className="space-y-3">
            {campaign.variants.map((v) => (
              <div key={v.id} className="rounded-lg border p-3 text-sm space-y-2">
                <p>{v.text}</p>
                <StatusBadge variant={v.claimStatus === 'verified' ? 'success' : 'warning'} label={`Claim check: ${v.claimStatus}`} />
              </div>
            ))}
          </div>
        </SectionCard>

        <SectionCard title="Tracked Links & Coupon Codes">
          <div className="space-y-2 text-xs">
            <div className="flex items-center justify-between rounded-lg border p-3">
              <span className="flex items-center gap-2 font-medium"><Tag className="h-3.5 w-3.5 text-primary" /> Coupon: GM-{campaign.id.toUpperCase()}</span>
              <Badge variant="outline">Offline POS & WhatsApp</Badge>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <span className="font-medium">Click-to-Chat Ref: wa.me/demo?text=GM_{campaign.id}</span>
              <Badge variant="outline">Tracked attribution</Badge>
            </div>
          </div>
        </SectionCard>
      </div>
    </div>
  );
}
