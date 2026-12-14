import { useMemo, useState } from 'react';
import { CalendarCheck, CalendarDays, Check, CheckCircle2, Edit3, Lightbulb, Plus, Send, Sparkles } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Progress } from '@/components/ui/progress';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Textarea } from '@/components/ui/textarea';
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { EmptyState, PageHeader, SectionCard, StatCard } from '@/components/shared/PageParts';
import { StatusBadge, statusVariant } from '@/components/shared/StatusBadge';
import { useCreatePost, usePosts, useUpdatePost } from '@/hooks/useApi';
import { daysAhead, formatDate } from '@/lib/format';
import { toast } from '@/hooks/use-toast';
import type { Language, PlannerPost } from '@/types';

const PILLARS: { value: PlannerPost['pillar']; label: string }[] = [
  { value: 'product', label: 'Product' },
  { value: 'brand_story', label: 'Brand story' },
  { value: 'customer_proof', label: 'Customer proof' },
  { value: 'education', label: 'Education' },
  { value: 'offer', label: 'Offer' },
];

const PLATFORMS: PlannerPost['platform'][] = ['instagram', 'whatsapp', 'facebook'];
const LANGUAGES: Language[] = ['English', 'Tamil', 'Hindi', 'Tanglish', 'Hinglish'];

export default function Planner() {
  const { data: posts, isLoading } = usePosts();
  const createPost = useCreatePost();
  const updatePost = useUpdatePost();

  const [view, setView] = useState<'week' | 'month' | 'list'>('week');
  const [pillarFilter, setPillarFilter] = useState<string>('all');
  const [selectedPost, setSelectedPost] = useState<PlannerPost | null>(null);
  const [editingPost, setEditingPost] = useState<PlannerPost | null>(null);
  const [editDate, setEditDate] = useState('');
  const [editPillar, setEditPillar] = useState<PlannerPost['pillar']>('product');

  const [addOpen, setAddOpen] = useState(false);
  const [newDate, setNewDate] = useState(daysAhead(2));
  const [newTime, setNewTime] = useState('10:30');
  const [newPlatform, setNewPlatform] = useState<PlannerPost['platform']>('instagram');
  const [newPillar, setNewPillar] = useState<PlannerPost['pillar']>('brand_story');
  const [newLang, setNewLang] = useState<Language>('Tamil');
  const [newAngle, setNewAngle] = useState('');
  const [newCaption, setNewCaption] = useState('');

  const filtered = useMemo(() => {
    const rows = posts ?? [];
    if (pillarFilter === 'all') return rows;
    return rows.filter((p) => p.pillar === pillarFilter);
  }, [posts, pillarFilter]);

  const pillarBalance = useMemo(() => {
    const counts: Record<string, number> = {};
    for (const p of PILLARS) counts[p.value] = 0;
    for (const row of posts ?? []) counts[row.pillar] = (counts[row.pillar] ?? 0) + 1;
    return counts;
  }, [posts]);

  const openEdit = (post: PlannerPost) => {
    setEditingPost(post);
    setEditDate(post.date);
    setEditPillar(post.pillar);
  };

  const handleSaveEdit = () => {
    if (!editingPost) return;
    updatePost.mutate(
      { id: editingPost.id, patch: { date: editDate, pillar: editPillar } },
      {
        onSuccess: () => {
          setEditingPost(null);
          toast({ title: 'Schedule updated', description: `Moved to ${formatDate(editDate)} (${editPillar.replace('_', ' ')}).` });
        },
      }
    );
  };

  const handleAddPost = () => {
    if (!newAngle.trim() || !newCaption.trim()) {
      toast({ title: 'Angle and caption required', variant: 'destructive' });
      return;
    }
    createPost.mutate(
      {
        date: newDate,
        time: newTime,
        platform: newPlatform,
        pillar: newPillar,
        angle: newAngle,
        language: newLang,
        status: 'draft',
        captionPreview: newCaption,
        verifiedEvent: false,
      },
      {
        onSuccess: () => {
          setAddOpen(false);
          setNewAngle('');
          setNewCaption('');
          toast({ title: 'Post added to calendar', description: 'Saved as draft for owner approval.' });
        },
      }
    );
  };

  const displayedPosts = useMemo(() => {
    if (view === 'week') return filtered.slice(0, 5);
    return filtered;
  }, [filtered, view]);

  const totalPosts = posts?.length ?? 0;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Social Media Content Planner"
        description="Ready-to-post packs with balanced pillars and language coverage. Automated social publishing is not claimed in MVP."
        actions={
          <Button onClick={() => setAddOpen(true)}>
            <Plus className="h-4 w-4" /> Add post
          </Button>
        }
      />

      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-4">
        <StatCard label="Planned posts" value={String(totalPosts)} loading={isLoading} icon={<CalendarDays className="h-3.5 w-3.5" />} tone="primary" />
        <StatCard label="Approved ready" value={String((posts ?? []).filter((p) => p.status === 'approved').length)} loading={isLoading} icon={<CheckCircle2 className="h-3.5 w-3.5" />} tone="success" />
        <StatCard label="Published" value={String((posts ?? []).filter((p) => p.status === 'published').length)} loading={isLoading} icon={<Sparkles className="h-3.5 w-3.5" />} tone="primary" />
        <StatCard label="Verified calendar hooks" value={String((posts ?? []).filter((p) => p.verifiedEvent).length)} hint="Distinct from synthetic dates" loading={isLoading} icon={<CalendarCheck className="h-3.5 w-3.5" />} tone="warning" />
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <SectionCard
          className="lg:col-span-8"
          title="Content schedule"
          description="Click a post to preview caption, move dates, approve or mark as published"
          actions={
            <div className="flex flex-wrap items-center gap-2">
              <Select value={pillarFilter} onValueChange={setPillarFilter}>
                <SelectTrigger className="h-8 w-36 text-xs"><SelectValue placeholder="All pillars" /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All pillars</SelectItem>
                  {PILLARS.map((p) => <SelectItem key={p.value} value={p.value}>{p.label}</SelectItem>)}
                </SelectContent>
              </Select>
              <Tabs value={view} onValueChange={(v) => setView(v as 'week' | 'month' | 'list')}>
                <TabsList className="h-8">
                  <TabsTrigger value="week" className="text-xs">Week</TabsTrigger>
                  <TabsTrigger value="month" className="text-xs">Month</TabsTrigger>
                  <TabsTrigger value="list" className="text-xs">List</TabsTrigger>
                </TabsList>
              </Tabs>
            </div>
          }
        >
          {isLoading && <Skeleton className="h-48 w-full" />}
          {!isLoading && displayedPosts.length === 0 ? (
            <EmptyState
              icon={<CalendarDays className="h-5 w-5" />}
              title="No posts match this pillar"
              description="Try switching to All pillars or add a new planned post."
              action={<Button size="sm" variant="outline" onClick={() => setPillarFilter('all')}>Show all pillars</Button>}
            />
          ) : (
            <div className={view === 'month' ? 'grid gap-3.5 sm:grid-cols-2' : 'space-y-3'}>
              {displayedPosts.map((post) => (
                <div key={post.id} className="rounded-xl border border-border/80 bg-muted/15 p-4 transition-all hover:border-border hover:bg-card hover:shadow-card">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="min-w-0 flex-1">
                      <div className="flex flex-wrap items-center gap-1.5 text-xs text-muted-foreground">
                        <CalendarDays className="h-3.5 w-3.5 text-primary" />
                        <span className="font-semibold text-foreground tabular-nums">{formatDate(post.date)} · {post.time}</span>
                        <Badge variant="outline" className="capitalize">{post.platform}</Badge>
                        <Badge variant="secondary">{post.language}</Badge>
                        <Badge variant={post.verifiedEvent ? 'success' : 'outline'}>
                          {post.verifiedEvent ? 'Verified calendar' : 'Synthetic event'}
                        </Badge>
                      </div>
                      <p className="mt-2 text-sm font-semibold text-foreground">{post.angle}</p>
                      <p className="mt-1 text-xs leading-relaxed text-muted-foreground line-clamp-2">{post.captionPreview}</p>
                    </div>
                    <div className="flex flex-col items-end gap-1.5">
                      <StatusBadge variant={statusVariant(post.status)} label={post.status} />
                      <span className="text-[11px] capitalize text-muted-foreground">Pillar: {post.pillar.replace('_', ' ')}</span>
                    </div>
                  </div>
                  <div className="mt-3 flex flex-wrap gap-2 border-t border-border/60 pt-3">
                    <Button size="sm" variant="outline" onClick={() => setSelectedPost(post)}>Preview</Button>
                    <Button size="sm" variant="outline" onClick={() => openEdit(post)}>
                      <Edit3 className="h-3 w-3" /> Move / Edit pillar
                    </Button>
                    {post.status === 'draft' && (
                      <Button
                        size="sm"
                        variant="secondary"
                        onClick={() => updatePost.mutate({ id: post.id, patch: { status: 'approved' } }, {
                          onSuccess: () => toast({ title: 'Post approved', description: 'Ready-to-post pack approved by owner.' }),
                        })}
                      >
                        <Check className="h-3 w-3" /> Approve
                      </Button>
                    )}
                    {post.status !== 'published' && (
                      <Button
                        size="sm"
                        onClick={() => updatePost.mutate({ id: post.id, patch: { status: 'published' } }, {
                          onSuccess: () => toast({ title: 'Marked as published', description: 'Manual publish recorded in the planner.' }),
                        })}
                      >
                        <Send className="h-3 w-3" /> Mark published
                      </Button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </SectionCard>

        <div className="lg:col-span-4 space-y-5">
          <SectionCard title="Planning intelligence" description="Optimizes for leads & sales over likes alone">
            <ul className="space-y-3 text-xs leading-relaxed text-muted-foreground">
              <li className="flex gap-2.5 rounded-lg border border-border/70 bg-muted/20 p-3">
                <Lightbulb className="h-4 w-4 shrink-0 text-amber-600" />
                <span><strong className="text-foreground">Avoid repeating angles:</strong> Alternate behind-the-scenes craft stories with buyer guides before posting another offer.</span>
              </li>
              <li className="flex gap-2.5 rounded-lg border border-border/70 bg-muted/20 p-3">
                <Lightbulb className="h-4 w-4 shrink-0 text-primary" />
                <span><strong className="text-foreground">Calendar authenticity:</strong> Verified Indian festival dates are tagged separately from planned slots.</span>
              </li>
              <li className="flex gap-2.5 rounded-lg border border-border/70 bg-muted/20 p-3">
                <Lightbulb className="h-4 w-4 shrink-0 text-success" />
                <span><strong className="text-foreground">Outcome focus:</strong> Brand Story & Education posts drove 2.1× more WhatsApp enquiries than raw discount flyers.</span>
              </li>
            </ul>
          </SectionCard>

          <SectionCard title="Pillar balance" description="Distribution across 5 content pillars">
            <div className="space-y-3 text-xs">
              {PILLARS.map((p) => {
                const count = pillarBalance[p.value] ?? 0;
                const pct = totalPosts > 0 ? Math.round((count / totalPosts) * 100) : 0;
                return (
                  <div key={p.value}>
                    <div className="mb-1 flex items-center justify-between">
                      <span className="font-medium text-foreground">{p.label}</span>
                      <span className="tabular-nums text-muted-foreground">{count} posts</span>
                    </div>
                    <Progress value={pct} className="h-1.5" />
                  </div>
                );
              })}
            </div>
          </SectionCard>
        </div>
      </div>

      <Dialog open={!!selectedPost} onOpenChange={(o) => !o && setSelectedPost(null)}>
        <DialogContent>
          <DialogHeader><DialogTitle>{selectedPost?.angle}</DialogTitle></DialogHeader>
          {selectedPost && (
            <div className="space-y-3 text-sm">
              <div className="flex flex-wrap gap-2">
                <Badge variant="outline" className="capitalize">{selectedPost.platform}</Badge>
                <Badge variant="secondary">{selectedPost.language}</Badge>
                <Badge variant="outline" className="capitalize">{selectedPost.pillar.replace('_', ' ')}</Badge>
              </div>
              <p className="rounded-xl border border-border/75 bg-muted/35 p-3.5 leading-relaxed">{selectedPost.captionPreview}</p>
              <p className="text-xs text-muted-foreground">
                Scheduled for {formatDate(selectedPost.date)} at {selectedPost.time} · Ready-to-post pack (manual publish in MVP).
              </p>
            </div>
          )}
        </DialogContent>
      </Dialog>

      <Dialog open={!!editingPost} onOpenChange={(o) => !o && setEditingPost(null)}>
        <DialogContent>
          <DialogHeader><DialogTitle>Move post or change pillar</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div className="space-y-1.5">
              <Label htmlFor="move-date">Scheduled date</Label>
              <Input id="move-date" type="date" value={editDate} onChange={(e) => setEditDate(e.target.value)} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="move-pillar">Content pillar</Label>
              <Select value={editPillar} onValueChange={(v) => setEditPillar(v as PlannerPost['pillar'])}>
                <SelectTrigger id="move-pillar"><SelectValue /></SelectTrigger>
                <SelectContent>
                  {PILLARS.map((p) => <SelectItem key={p.value} value={p.value}>{p.label}</SelectItem>)}
                </SelectContent>
              </Select>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setEditingPost(null)}>Cancel</Button>
            <Button onClick={handleSaveEdit}>Save changes</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={addOpen} onOpenChange={setAddOpen}>
        <DialogContent>
          <DialogHeader><DialogTitle>Add planned post</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label htmlFor="np-date">Date</Label>
                <Input id="np-date" type="date" value={newDate} onChange={(e) => setNewDate(e.target.value)} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="np-time">Time</Label>
                <Input id="np-time" type="time" value={newTime} onChange={(e) => setNewTime(e.target.value)} />
              </div>
            </div>
            <div className="grid grid-cols-3 gap-2">
              <div className="space-y-1.5">
                <Label>Platform</Label>
                <Select value={newPlatform} onValueChange={(v) => setNewPlatform(v as PlannerPost['platform'])}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>{PLATFORMS.map((pl) => <SelectItem key={pl} value={pl}>{pl}</SelectItem>)}</SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label>Pillar</Label>
                <Select value={newPillar} onValueChange={(v) => setNewPillar(v as PlannerPost['pillar'])}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>{PILLARS.map((pl) => <SelectItem key={pl.value} value={pl.value}>{pl.label}</SelectItem>)}</SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label>Language</Label>
                <Select value={newLang} onValueChange={(v) => setNewLang(v as Language)}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>{LANGUAGES.map((l) => <SelectItem key={l} value={l}>{l}</SelectItem>)}</SelectContent>
                </Select>
              </div>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="np-angle">Content angle</Label>
              <Input id="np-angle" value={newAngle} onChange={(e) => setNewAngle(e.target.value)} placeholder="e.g. Behind the scenes brass polishing" />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="np-cap">Caption preview</Label>
              <Textarea id="np-cap" rows={3} value={newCaption} onChange={(e) => setNewCaption(e.target.value)} />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setAddOpen(false)}>Cancel</Button>
            <Button onClick={handleAddPost}>Save to planner</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
