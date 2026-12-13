import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, Plus, Save } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Skeleton } from '@/components/ui/skeleton';
import { Textarea } from '@/components/ui/textarea';
import { PageHeader, SectionCard } from '@/components/shared/PageParts';
import { useAddBrandStory, useBrand, useProducts, useUpdateBrand } from '@/hooks/useApi';
import { toast } from '@/hooks/use-toast';

export default function BrandProfile() {
  const { data, isLoading } = useBrand();
  const { data: products } = useProducts();
  const updateBrand = useUpdateBrand();
  const addStory = useAddBrandStory();

  const [bizName, setBizName] = useState('');
  const [bizType, setBizType] = useState('');
  const [location, setLocation] = useState('');
  const [primaryLang, setPrimaryLang] = useState('');
  const [targetAudience, setTargetAudience] = useState('');
  const [tone, setTone] = useState('');
  const [wordsToUse, setWordsToUse] = useState('');
  const [wordsToAvoid, setWordsToAvoid] = useState('');
  const [localExpr, setLocalExpr] = useState('');
  const [honorifics, setHonorifics] = useState('');

  const [storyTitle, setStoryTitle] = useState('');
  const [storySummary, setStorySummary] = useState('');

  useEffect(() => {
    if (!data) return;
    setBizName(data.business.name);
    setBizType(data.business.type);
    setLocation(data.business.location);
    setPrimaryLang(data.business.primaryLanguage);
    setTargetAudience(data.extra.targetAudience);
    setTone(data.extra.tone);
    setWordsToUse(data.extra.wordsToUse.join(', '));
    setWordsToAvoid(data.extra.wordsToAvoid.join(', '));
    setLocalExpr(data.extra.localExpressions.join(', '));
    setHonorifics(data.extra.honorifics.join(', '));
  }, [data]);

  const handleSaveProfile = () => {
    updateBrand.mutate(
      {
        business: { name: bizName, type: bizType, location, primaryLanguage: primaryLang },
        extra: {
          targetAudience,
          tone,
          wordsToUse: wordsToUse.split(',').map((s) => s.trim()).filter(Boolean),
          wordsToAvoid: wordsToAvoid.split(',').map((s) => s.trim()).filter(Boolean),
          localExpressions: localExpr.split(',').map((s) => s.trim()).filter(Boolean),
          honorifics: honorifics.split(',').map((s) => s.trim()).filter(Boolean),
        },
      },
      {
        onSuccess: () => toast({ title: 'Brand profile saved', description: 'Content Studio & Follow-ups will use your updated voice and glossary.' }),
      }
    );
  };

  const handleAddStory = () => {
    if (!storyTitle.trim() || !storySummary.trim()) {
      toast({ title: 'Title and story summary are required', variant: 'destructive' });
      return;
    }
    addStory.mutate(
      { title: storyTitle.trim(), summary: storySummary.trim() },
      {
        onSuccess: () => {
          setStoryTitle('');
          setStorySummary('');
          toast({ title: 'Brand story added', description: 'Available for grounded storytelling in Content Studio.' });
        },
      }
    );
  };

  if (isLoading) return <Skeleton className="h-64 w-full" />;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Brand Profile & Knowledge"
        description="Your authentic business story, tone, and local expressions so AI never produces generic copy."
        actions={
          <Button onClick={handleSaveProfile} disabled={updateBrand.isPending}>
            <Save className="mr-1.5 h-4 w-4" /> Save profile
          </Button>
        }
      />

      <div className="grid gap-6 lg:grid-cols-2">
        <SectionCard title="Business identity & audience">
          <div className="space-y-3">
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1"><Label>Business name</Label><Input value={bizName} onChange={(e) => setBizName(e.target.value)} /></div>
              <div className="space-y-1"><Label>Industry / type</Label><Input value={bizType} onChange={(e) => setBizType(e.target.value)} /></div>
              <div className="space-y-1"><Label>Location</Label><Input value={location} onChange={(e) => setLocation(e.target.value)} /></div>
              <div className="space-y-1"><Label>Primary language</Label><Input value={primaryLang} onChange={(e) => setPrimaryLang(e.target.value)} /></div>
            </div>
            <div className="space-y-1"><Label>Target audience</Label><Input value={targetAudience} onChange={(e) => setTargetAudience(e.target.value)} /></div>
            <div className="space-y-1"><Label>Brand tone of voice</Label><Input value={tone} onChange={(e) => setTone(e.target.value)} /></div>
          </div>
        </SectionCard>

        <SectionCard title="Local vocabulary & glossary" description="Preserves Tamil/Tanglish/Hindi phrasing rather than translating to English">
          <div className="space-y-3">
            <div className="space-y-1"><Label>Words to use (comma-separated)</Label><Textarea rows={2} value={wordsToUse} onChange={(e) => setWordsToUse(e.target.value)} /></div>
            <div className="space-y-1"><Label>Words to avoid</Label><Textarea rows={2} value={wordsToAvoid} onChange={(e) => setWordsToAvoid(e.target.value)} /></div>
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1"><Label>Local expressions</Label><Input value={localExpr} onChange={(e) => setLocalExpr(e.target.value)} /></div>
              <div className="space-y-1"><Label>Respectful honorifics</Label><Input value={honorifics} onChange={(e) => setHonorifics(e.target.value)} /></div>
            </div>
          </div>
        </SectionCard>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <SectionCard className="lg:col-span-7" title="Approved brand stories" description="Grounded material used by Content Studio">
          <div className="space-y-3">
            {(data?.stories ?? []).map((s) => (
              <div key={s.id} className="rounded-lg border p-3 text-sm">
                <p className="font-medium flex items-center gap-2"><BookOpen className="h-3.5 w-3.5 text-primary" /> {s.title}</p>
                <p className="mt-1 text-xs text-muted-foreground">{s.summary}</p>
              </div>
            ))}
          </div>
        </SectionCard>

        <SectionCard className="lg:col-span-5" title="Add brand story & catalogue link">
          <div className="space-y-3">
            <div className="space-y-1"><Label>Story title</Label><Input value={storyTitle} onChange={(e) => setStoryTitle(e.target.value)} placeholder="e.g. How our brass lamps are hand-polished" /></div>
            <div className="space-y-1"><Label>Story summary</Label><Textarea rows={3} value={storySummary} onChange={(e) => setStorySummary(e.target.value)} /></div>
            <Button size="sm" onClick={handleAddStory} disabled={addStory.isPending}><Plus className="mr-1.5 h-3.5 w-3.5" /> Add story</Button>

            <div className="mt-4 border-t pt-3 text-xs space-y-2">
              <p className="font-medium text-foreground">Connected catalogue ({products?.length ?? 0} items)</p>
              <div className="flex flex-wrap gap-1.5">
                {(products ?? []).slice(0, 4).map((p) => <Badge key={p.id} variant="outline">{p.name}</Badge>)}
              </div>
              <Button asChild size="sm" variant="link" className="px-0"><Link to="/catalogue">Manage products & claims →</Link></Button>
            </div>
          </div>
        </SectionCard>
      </div>
    </div>
  );
}
