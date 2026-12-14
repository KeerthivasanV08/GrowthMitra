import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, CheckCircle2, FileUp, MessageCircle, Sparkles } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Textarea } from '@/components/ui/textarea';
import { PageHeader, SectionCard } from '@/components/shared/PageParts';
import { useBrand, useCopilotPlan, useProducts, useUpdateBrand } from '@/hooks/useApi';
import { toast } from '@/hooks/use-toast';
import type { Language } from '@/types';

const WEEKLY_REVIEW: Record<Language, { title: string; wins: string; risks: string; missed: string; actions: string[] }> = {
  English: {
    title: 'Weekly Business Review (English)',
    wins: 'Confirmed ₹1,25,250 in orders from Pongal hampers and wholesale sarees; 74% consent coverage.',
    risks: 'Weekend median reply time rose to 9h; 1 contact withdrew consent after repeated follow-ups.',
    missed: '3 hot enquiries (Priya, Fatima, Rekha) asked for quotes in the last 24h without follow-up yet.',
    actions: ['Reply to Priya Mohan & Fatima Begum first today.', 'Record missing marketing consent for Fatima before any campaign.', 'Publish the Madurai brass workshop story before weekend offers.'],
  },
  Tamil: {
    title: 'வாராந்திர வணிக சுருக்கம் (தமிழ்)',
    wins: 'பொங்கல் பரிசு தொகுப்புகள் மற்றும் கைத்தறி புடவைகள் மூலம் ₹1,25,250 ஆர்டர்கள் உறுதி செய்யப்பட்டுள்ளன.',
    risks: 'வார இறுதியில் பதில் நேரம் 9 மணி நேரமாக உயர்ந்துள்ளது; 1 வாடிக்கையாளர் அனுமதியை திரும்பப் பெற்றார்.',
    missed: 'கடந்த 24 மணி நேரத்தில் 3 முக்கிய வாடிக்கையாளர்கள் விலைப்பட்டியல் கேட்டு காத்திருக்கின்றனர்.',
    actions: ['பிரியா மற்றும் பாத்திமா ஆகியோருக்கு இன்று முதலில் பதில் அளிக்கவும்.', 'புதிய பிரச்சாரத்திற்கு முன் அனுமதி நிலைமையை உறுதி செய்யவும்.', 'மதுரை பட்டறை கதையை முதலில் பகிரவும்.'],
  },
  Hindi: {
    title: 'साप्ताहिक व्यवसाय समीक्षा (हिन्दी)',
    wins: 'पोंगल हैम्पर और हैंडलूम साड़ियों से ₹1,25,250 के ऑर्डर कन्फर्म हुए; 74% सहमति कवरेज।',
    risks: 'सप्ताहांत में जवाब देने का समय 9 घंटे तक बढ़ गया; 1 संपर्क ने सहमति वापस ली।',
    missed: 'पिछले 24 घंटों में 3 हाई-इंटेंट लीड्स को अभी कोटेशन नहीं भेजा गया है।',
    actions: ['आज सबसे पहले प्रिया और फातिमा को जवाब दें।', 'कैंपेन से पहले सहमति रिकॉर्ड पूरा करें।', 'ऑफर से पहले कारीगरों की कहानी साझा करें।'],
  },
  Tanglish: {
    title: 'Weekly Review (Tanglish)',
    wins: 'Pongal hampers & Chettinad sarees moolama ₹1,25,250 orders confirm aagirukku.',
    risks: 'Weekend reply time 9 hrs aagiduchu; 1 contact opt-out pannirukkanga.',
    missed: 'Last 24 hrs la 3 hot leads quote kettu wait panraanga.',
    actions: ['Innaiku modhalla Priya & Fatima ku reply pannunga.', 'Campaign munnaadi consent check complete pannunga.', 'Workshop story post pannitu offer podunga.'],
  },
  Hinglish: {
    title: 'Weekly Review (Hinglish)',
    wins: 'Pongal hampers aur handloom orders se ₹1,25,250 confirm hue; 74% consent coverage.',
    risks: 'Weekend reply time 9h ho gaya; 1 customer ne consent withdraw kiya.',
    missed: '3 hot enquiries pichle 24h se quotation ka wait kar rahi hain.',
    actions: ['Aaj sabse pehle Priya aur Fatima ko reply karein.', 'Campaign se pehle consent records complete karein.', 'Offer se pehle brand story post karein.'],
  },
};

export default function Copilot() {
  const { data: brandData } = useBrand();
  const { data: products } = useProducts();
  const { data: copilotPlan } = useCopilotPlan();
  const updateBrand = useUpdateBrand();

  const [bizName, setBizName] = useState(brandData?.business.name ?? 'Ananya Handicrafts');
  const [category, setCategory] = useState(brandData?.business.type ?? 'Handicrafts and local products');
  const [location, setLocation] = useState(brandData?.business.location ?? 'Madurai, Tamil Nadu');
  const [productsDesc, setProductsDesc] = useState('Brass Annam lamps, Chettinad cotton sarees, Terracotta jewellery');
  const [audience, setAudience] = useState('Wedding planners, local families & corporate gifting buyers');
  const [language, setLanguage] = useState<Language>('Tamil');
  const [objective, setObjective] = useState('Convert festive WhatsApp enquiries faster without spamming');
  const [storyInput, setStoryInput] = useState('Family brass workshop in Madurai crafting handmade lamps since 1978.');
  const [csvFilename, setCsvFilename] = useState<string | null>(null);
  const [planReady, setPlanReady] = useState(true);

  const handleSaveOnboarding = () => {
    updateBrand.mutate(
      {
        business: { name: bizName, type: category, location, primaryLanguage: language },
        extra: { targetAudience: audience },
      },
      {
        onSuccess: () => {
          setPlanReady(true);
          toast({
            title: 'Growth plan updated',
            description: `Tailored for ${bizName} in ${language}.`,
          });
        },
      }
    );
  };

  const review = WEEKLY_REVIEW[language];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Growth Copilot"
        description="Let's grow your business, one step at a time. Guided onboarding and weekly review — no prompts or webhooks needed."
      />

      <div className="rounded-xl border border-primary/20 bg-gradient-to-r from-primary/[0.06] via-secondary/60 to-card p-5 shadow-card">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-start gap-3">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary text-primary-foreground shadow-sm">
              <Sparkles className="h-4 w-4" />
            </div>
            <div>
              <p className="text-base font-semibold text-foreground">
                Let&apos;s grow your business, one step at a time.
              </p>
              <p className="mt-0.5 text-xs text-muted-foreground">
                Focused strictly on your MSME enquiries, consent, products, and measurable campaigns.
              </p>
            </div>
          </div>
          <Badge variant="warning" className="gap-1.5">
            <MessageCircle className="h-3.5 w-3.5" /> WhatsApp Sandbox: Sandbox-only; no live webhook connected
          </Badge>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <SectionCard className="lg:col-span-6 h-fit" title="Guided business onboarding" description="Describe your business in plain words">
          <div className="space-y-3.5">
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1.5"><Label>Business name</Label><Input value={bizName} onChange={(e) => setBizName(e.target.value)} /></div>
              <div className="space-y-1.5"><Label>Business category</Label><Input value={category} onChange={(e) => setCategory(e.target.value)} /></div>
              <div className="space-y-1.5"><Label>Location</Label><Input value={location} onChange={(e) => setLocation(e.target.value)} /></div>
              <div className="space-y-1.5">
                <Label>Preferred language</Label>
                <Select value={language} onValueChange={(v) => setLanguage(v as Language)}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    {(['Tamil', 'English', 'Hindi', 'Tanglish', 'Hinglish'] as Language[]).map((l) => (
                      <SelectItem key={l} value={l}>{l}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="space-y-1.5"><Label>Products / services</Label><Input value={productsDesc} onChange={(e) => setProductsDesc(e.target.value)} /></div>
            <div className="space-y-1.5"><Label>Target audience</Label><Input value={audience} onChange={(e) => setAudience(e.target.value)} /></div>
            <div className="space-y-1.5"><Label>Main growth objective</Label><Input value={objective} onChange={(e) => setObjective(e.target.value)} /></div>
            <div className="space-y-1.5"><Label>Short brand story</Label><Textarea rows={2} value={storyInput} onChange={(e) => setStoryInput(e.target.value)} /></div>

            <div className="flex flex-wrap items-center gap-3 pt-1">
              <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-dashed border-border bg-muted/25 px-3.5 py-2 text-xs font-medium transition-colors hover:border-primary/40 hover:bg-muted/50">
                <FileUp className="h-3.5 w-3.5 text-primary" />
                <span>{csvFilename ? `CSV ready: ${csvFilename}` : 'Upload leads / catalogue CSV'}</span>
                <input
                  type="file"
                  accept=".csv"
                  className="hidden"
                  onChange={(e) => {
                    const f = e.target.files?.[0];
                    if (f) {
                      setCsvFilename(f.name);
                      toast({ title: 'CSV attached', description: `${f.name} ready for column mapping in Leads.` });
                    }
                  }}
                />
              </label>
              <span className="text-xs text-muted-foreground">{products?.length ?? 7} catalogue items loaded</span>
            </div>

            <Button className="w-full" onClick={handleSaveOnboarding} disabled={updateBrand.isPending}>
              Update personalised growth plan
            </Button>
          </div>
        </SectionCard>

        <div className="lg:col-span-6 space-y-5">
          {planReady && (
            <SectionCard title="Your 5-step prioritised action plan" description={`Based on ${bizName} (${location})`}>
              <ol className="space-y-2.5 text-xs">
                {(copilotPlan?.steps ?? []).map((item, idx) => (
                  <li key={item.step} className="group flex items-start justify-between gap-3 rounded-xl border border-border/80 bg-muted/15 p-3 transition-colors hover:bg-card hover:shadow-card">
                    <div className="flex items-start gap-2.5">
                      <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-primary/10 text-[10.5px] font-semibold text-primary">
                        {idx + 1}
                      </span>
                      <div>
                        <p className="font-semibold text-foreground flex items-center gap-1.5">
                          <CheckCircle2 className="h-3.5 w-3.5 text-primary" /> {item.step}
                        </p>
                        <p className="text-muted-foreground mt-0.5 leading-relaxed">{item.detail}</p>
                      </div>
                    </div>
                    <Button asChild size="sm" variant="ghost" className="shrink-0">
                      <Link to={item.to}>
                        Open <ArrowRight className="h-3 w-3 transition-transform group-hover:translate-x-0.5" />
                      </Link>
                    </Button>
                  </li>
                ))}
              </ol>
            </SectionCard>
          )}

          <SectionCard title={review.title} description="Generated in your selected business language">
            <div className="space-y-3 text-xs leading-relaxed">
              <div className="rounded-lg border border-success/25 bg-success/5 p-3">
                <strong className="text-success">Wins: </strong>
                <span className="text-foreground/90">{review.wins}</span>
              </div>
              <div className="rounded-lg border border-danger/25 bg-danger/5 p-3">
                <strong className="text-danger">Risks: </strong>
                <span className="text-foreground/90">{review.risks}</span>
              </div>
              <div className="rounded-lg border border-amber-600/25 bg-amber-500/10 p-3">
                <strong className="text-amber-800">Missed opportunities: </strong>
                <span className="text-foreground/90">{review.missed}</span>
              </div>
              <div className="pt-2 border-t border-border/70">
                <p className="font-semibold text-foreground mb-1.5">Recommended next actions:</p>
                <ul className="list-disc pl-4 space-y-1 text-muted-foreground">
                  {review.actions.map((a) => <li key={a}>{a}</li>)}
                </ul>
              </div>
            </div>
          </SectionCard>
        </div>
      </div>
    </div>
  );
}
