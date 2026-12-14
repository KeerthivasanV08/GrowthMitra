import { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  BookOpen,
  Check,
  CheckCircle2,
  Copy,
  Edit3,
  RefreshCw,
  ShieldAlert,
  Sparkles,
  Tag,
} from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { Textarea } from '@/components/ui/textarea';
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { PageHeader, SectionCard } from '@/components/shared/PageParts';
import { ScoreBar, StatusBadge } from '@/components/shared/StatusBadge';
import { useBrand, useGenerateContent, useGeneratedContent, useProducts, useUpdateGeneratedContent } from '@/hooks/useApi';
import { toast } from '@/hooks/use-toast';
import type { GeneratedContent, Language } from '@/types';

const LANGUAGES: Language[] = ['English', 'Tamil', 'Hindi', 'Tanglish', 'Hinglish'];

const angleMeta: Record<GeneratedContent['angle'], { label: string; icon: typeof BookOpen }> = {
  story: { label: 'Story-based', icon: BookOpen },
  offer: { label: 'Offer-based', icon: Tag },
  educational: { label: 'Educational / How-to', icon: Sparkles },
};

export default function ContentStudio() {
  const { data: products } = useProducts();
  const { data: brandData } = useBrand();
  const { data: contents, isLoading } = useGeneratedContent();
  const generateMut = useGenerateContent();
  const updateMut = useUpdateGeneratedContent();

  const [objective, setObjective] = useState('Drive festive inquiries');
  const [productId, setProductId] = useState('p-1');
  const [audience, setAudience] = useState('Wedding & festive gift buyers in Tamil Nadu');
  const [platform, setPlatform] = useState('Instagram & WhatsApp');
  const [language, setLanguage] = useState<Language>('English');
  const [tone, setTone] = useState('Warm & artisan-proud');
  const [format, setFormat] = useState('Caption + WhatsApp Broadcast');
  const [offerText, setOfferText] = useState('10% off on orders of 20+ pieces');
  const [instructions, setInstructions] = useState('');

  const [approvedIds, setApprovedIds] = useState<Record<string, boolean>>({});
  const [savedIds, setSavedIds] = useState<Record<string, boolean>>({});
  const [editing, setEditing] = useState<GeneratedContent | null>(null);
  const [editHeadline, setEditHeadline] = useState('');
  const [editCaption, setEditCaption] = useState('');

  const selectedProduct = products?.find((p) => p.id === productId) ?? products?.[0];

  const handleGenerate = () => {
    generateMut.mutate(
      { objective, productId, audience, platform, language, tone, format, offerText, instructions },
      {
        onSuccess: () => {
          toast({
            title: '3 grounded content directions ready',
            description: `Drafted in ${language} from ${brandData?.business.name ?? 'brand'} stories and product catalogue.`,
          });
        },
      }
    );
  };

  const handleCopy = async (item: GeneratedContent) => {
    try {
      await navigator.clipboard.writeText(`${item.headline}\n\n${item.caption}\n\n${item.cta}`);
      toast({ title: 'Copied to clipboard', description: `${angleMeta[item.angle].label} draft copied.` });
    } catch {
      toast({ title: 'Copy ready', description: 'Select and copy the text directly if clipboard access is restricted.' });
    }
  };

  const openEdit = (item: GeneratedContent) => {
    setEditing(item);
    setEditHeadline(item.headline);
    setEditCaption(item.caption);
  };

  const saveEdit = () => {
    if (!editing) return;
    updateMut.mutate(
      { id: editing.id, patch: { headline: editHeadline, caption: editCaption } },
      {
        onSuccess: () => {
          setEditing(null);
          toast({ title: 'Draft updated', description: 'Changes saved to your content workspace.' });
        },
      }
    );
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI Content Studio"
        description="Brand-grounded marketing drafts with novelty checks and deterministic catalogue claim verification. Nothing publishes automatically."
        actions={
          <div className="flex flex-wrap gap-2">
            <Button asChild variant="outline" size="sm"><Link to="/brand">Manage Brand Profile</Link></Button>
            <Button asChild variant="outline" size="sm"><Link to="/catalogue">Product Catalogue</Link></Button>
          </div>
        }
      />

      <div className="grid gap-6 lg:grid-cols-12">
        <SectionCard
          className="lg:col-span-5 h-fit"
          title="Create grounded content"
          description="Grounded in your business profile, brand stories, catalogue & glossary"
        >
          <div className="space-y-4">
            <div className="rounded-xl border border-primary/20 bg-primary/[0.04] p-3.5 text-xs space-y-2">
              <p className="font-semibold text-foreground">Grounding sources active</p>
              <div className="flex flex-wrap gap-1.5">
                <Badge variant="outline">{brandData?.business.name ?? 'Ananya Handicrafts'}</Badge>
                <Badge variant="outline">{brandData?.stories.length ?? 3} Brand Stories</Badge>
                <Badge variant="outline">{products?.length ?? 7} Catalogue Items</Badge>
                <Badge variant="outline">Glossary & Honorifics</Badge>
              </div>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="cs-obj">Objective</Label>
                <Select value={objective} onValueChange={setObjective}>
                  <SelectTrigger id="cs-obj"><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Drive festive inquiries">Drive festive inquiries</SelectItem>
                    <SelectItem value="Promote new arrival">Promote new arrival</SelectItem>
                    <SelectItem value="Educate buyers on craft">Educate buyers on craft</SelectItem>
                    <SelectItem value="Bulk / B2B outreach">Bulk / B2B outreach</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="cs-prod">Product / Service</Label>
                <Select value={productId} onValueChange={setProductId}>
                  <SelectTrigger id="cs-prod"><SelectValue /></SelectTrigger>
                  <SelectContent>
                    {(products ?? []).map((p) => (
                      <SelectItem key={p.id} value={p.id}>{p.name} (₹{p.price})</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="cs-aud">Target audience</Label>
              <Input id="cs-aud" value={audience} onChange={(e) => setAudience(e.target.value)} />
            </div>

            <div className="grid gap-3 sm:grid-cols-3">
              <div className="space-y-1.5">
                <Label htmlFor="cs-lang">Language</Label>
                <Select value={language} onValueChange={(v) => setLanguage(v as Language)}>
                  <SelectTrigger id="cs-lang"><SelectValue /></SelectTrigger>
                  <SelectContent>
                    {LANGUAGES.map((l) => <SelectItem key={l} value={l}>{l}</SelectItem>)}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="cs-plat">Platform</Label>
                <Select value={platform} onValueChange={setPlatform}>
                  <SelectTrigger id="cs-plat"><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Instagram & WhatsApp">Instagram & WhatsApp</SelectItem>
                    <SelectItem value="WhatsApp Status">WhatsApp Status</SelectItem>
                    <SelectItem value="Facebook Page">Facebook Page</SelectItem>
                    <SelectItem value="Instagram Reel Caption">Instagram Reel Caption</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="cs-tone">Tone</Label>
                <Select value={tone} onValueChange={setTone}>
                  <SelectTrigger id="cs-tone"><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Warm & artisan-proud">Warm & artisan-proud</SelectItem>
                    <SelectItem value="Direct & informative">Direct & informative</SelectItem>
                    <SelectItem value="Festive & celebratory">Festive & celebratory</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="cs-fmt">Content format</Label>
                <Select value={format} onValueChange={setFormat}>
                  <SelectTrigger id="cs-fmt"><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Caption + WhatsApp Broadcast">Caption + WhatsApp Broadcast</SelectItem>
                    <SelectItem value="Carousel Outline">Carousel Outline</SelectItem>
                    <SelectItem value="Short Story Post">Short Story Post</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="cs-offer">Campaign or offer</Label>
                <Input id="cs-offer" value={offerText} onChange={(e) => setOfferText(e.target.value)} placeholder="e.g. 10% off on 20+ units" />
              </div>
            </div>

            {selectedProduct && (
              <div className="rounded-xl border border-border/80 bg-muted/30 p-3.5 text-xs text-muted-foreground space-y-1">
                <p className="font-semibold text-foreground">Guardrails for {selectedProduct.name}</p>
                <p>
                  Max discount: <strong className="text-foreground tabular-nums">{selectedProduct.discountLimitPct}%</strong> · Stock:{' '}
                  <strong className="text-foreground tabular-nums">{selectedProduct.stock}</strong>
                </p>
                <p>Avoid claims: {selectedProduct.prohibitedClaims.join(', ')}</p>
              </div>
            )}

            <div className="space-y-1.5">
              <Label htmlFor="cs-inst">Additional instructions (optional)</Label>
              <Textarea id="cs-inst" rows={2} value={instructions} onChange={(e) => setInstructions(e.target.value)} placeholder="Mention Madurai workshop heritage or gift packaging…" />
            </div>

            <Button className="w-full" onClick={handleGenerate} disabled={generateMut.isPending}>
              <Sparkles className="h-4 w-4" />
              {generateMut.isPending ? 'Generating grounded drafts…' : 'Generate 3 creative directions'}
            </Button>
          </div>
        </SectionCard>

        <div className="lg:col-span-7 space-y-4">
          {isLoading && (
            <div className="space-y-4">
              <Skeleton className="h-56 w-full" />
              <Skeleton className="h-56 w-full" />
            </div>
          )}
          {(contents ?? []).map((item) => {
            const meta = angleMeta[item.angle];
            const Icon = meta.icon;
            const isApproved = !!approvedIds[item.id] || !!(item as GeneratedContent & { approved?: boolean }).approved;
            const isSaved = !!savedIds[item.id];

            return (
              <SectionCard
                key={item.id}
                title={item.headline}
                description={`${meta.label} · Language: ${item.language}`}
                actions={
                  <div className="flex flex-wrap items-center gap-1.5">
                    <StatusBadge
                      variant={item.claimStatus === 'verified' ? 'success' : 'warning'}
                      label={item.claimStatus === 'verified' ? 'Claims verified' : 'Owner review needed'}
                    />
                    {isApproved && <StatusBadge variant="primary" label="Owner approved" />}
                  </div>
                }
              >
                <div className="space-y-4">
                  <div className="flex items-center gap-2 text-xs text-muted-foreground">
                    <div className="flex h-6 w-6 items-center justify-center rounded-md bg-primary/10 text-primary">
                      <Icon className="h-3.5 w-3.5" />
                    </div>
                    <span>Angle: <strong className="text-foreground">{meta.label}</strong></span>
                  </div>

                  <p className="rounded-xl border border-border/70 bg-muted/35 p-4 text-sm leading-relaxed text-foreground whitespace-pre-wrap">
                    {item.caption}
                  </p>

                  <p className="inline-flex items-center gap-1.5 rounded-md bg-primary/8 px-2.5 py-1 text-xs font-medium text-primary">
                    Call to action: {item.cta}
                  </p>

                  <div className="grid gap-4 sm:grid-cols-2 rounded-xl border border-border/80 bg-card p-3.5 text-xs">
                    <div>
                      <div className="mb-1.5 flex justify-between">
                        <span className="text-muted-foreground">Novelty vs market & past posts</span>
                        <span className="font-semibold tabular-nums text-foreground">{item.noveltyScore}/100</span>
                      </div>
                      <ScoreBar value={item.noveltyScore} />
                      <p className="mt-1.5 text-[11px] text-muted-foreground">
                        Similarity overlap: {item.similarityPct}% (not legal copyright clearance)
                      </p>
                    </div>
                    <div className="space-y-1.5">
                      <p className="font-semibold text-foreground">Deterministic claim verification</p>
                      {item.claims.map((c, idx) => (
                        <div key={idx} className="flex items-start gap-1.5">
                          {c.status === 'verified' ? (
                            <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-success" />
                          ) : (
                            <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-600" />
                          )}
                          <span className="leading-snug">
                            {c.text}{' '}
                            {c.status !== 'verified' && (
                              <span className="font-medium text-amber-800">({c.status.replace('_', ' ')})</span>
                            )}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  <p className="flex items-center gap-1.5 text-[11px] text-muted-foreground">
                    <ShieldAlert className="h-3.5 w-3.5 shrink-0" />
                    {item.aiDisclosure}
                  </p>

                  <div className="flex flex-wrap items-center gap-2 border-t border-border/70 pt-3">
                    <Button size="sm" variant="outline" onClick={() => openEdit(item)}>
                      <Edit3 className="h-3.5 w-3.5" /> Edit
                    </Button>
                    <Button size="sm" variant="outline" onClick={handleGenerate} disabled={generateMut.isPending}>
                      <RefreshCw className={`h-3.5 w-3.5 ${generateMut.isPending ? 'animate-spin' : ''}`} /> Regenerate
                    </Button>
                    <Button size="sm" variant="outline" onClick={() => handleCopy(item)}>
                      <Copy className="h-3.5 w-3.5" /> Copy
                    </Button>
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() => {
                        setSavedIds((s) => ({ ...s, [item.id]: true }));
                        toast({ title: 'Draft saved', description: 'Saved to your content workspace.' });
                      }}
                    >
                      {isSaved ? 'Saved' : 'Save draft'}
                    </Button>
                    <Button
                      size="sm"
                      onClick={() => {
                        updateMut.mutate(
                          { id: item.id, patch: { approved: true } },
                          {
                            onSuccess: () => {
                              setApprovedIds((s) => ({ ...s, [item.id]: true }));
                              toast({
                                title: 'Content approved for scheduling',
                                description: 'Human approval persisted. Manual posting or planner scheduling required.',
                              });
                            },
                            onError: (e) => toast({ title: 'Approval failed', description: e.message, variant: 'destructive' }),
                          }
                        );
                      }}
                    >
                      <Check className="h-3.5 w-3.5" /> {isApproved ? 'Approved' : 'Approve'}
                    </Button>
                  </div>
                </div>
              </SectionCard>
            );
          })}
        </div>
      </div>

      <Dialog open={!!editing} onOpenChange={(o) => !o && setEditing(null)}>
        <DialogContent>
          <DialogHeader><DialogTitle>Edit content draft</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div className="space-y-1.5">
              <Label htmlFor="edit-hl">Headline</Label>
              <Input id="edit-hl" value={editHeadline} onChange={(e) => setEditHeadline(e.target.value)} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="edit-cap">Caption</Label>
              <Textarea id="edit-cap" rows={5} value={editCaption} onChange={(e) => setEditCaption(e.target.value)} />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setEditing(null)}>Cancel</Button>
            <Button onClick={saveEdit} disabled={updateMut.isPending}>Save changes</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
