import { useMemo, useState } from 'react';
import { AlertCircle, CheckCircle2, Edit3, Eye, Layers, Package, Plus, Search, X } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { Switch } from '@/components/ui/switch';
import { Textarea } from '@/components/ui/textarea';
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Sheet, SheetContent, SheetHeader, SheetTitle } from '@/components/ui/sheet';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { EmptyState, PageHeader, SectionCard, StatCard } from '@/components/shared/PageParts';
import { StatusBadge } from '@/components/shared/StatusBadge';
import { useCreateProduct, useProducts, useUpdateProduct } from '@/hooks/useApi';
import { formatINR } from '@/lib/format';
import { toast } from '@/hooks/use-toast';
import type { Product } from '@/types';

export default function Catalogue() {
  const { data: products, isLoading } = useProducts();
  const createProduct = useCreateProduct();
  const updateProduct = useUpdateProduct();

  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('all');
  const [drawerProduct, setDrawerProduct] = useState<Product | null>(null);

  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<Product | null>(null);
  const [name, setName] = useState('');
  const [cat, setCat] = useState('Brass lamps');
  const [price, setPrice] = useState(1200);
  const [stock, setStock] = useState(25);
  const [discountLimitPct, setDiscountLimitPct] = useState(10);
  const [minMarginPct, setMinMarginPct] = useState(25);
  const [approvedText, setApprovedText] = useState('');
  const [prohibitedText, setProhibitedText] = useState('');

  const categories = useMemo(
    () => Array.from(new Set((products ?? []).map((p) => p.category))),
    [products]
  );

  const filtered = useMemo(() => {
    const rows = products ?? [];
    return rows.filter((p) => {
      if (category !== 'all' && p.category !== category) return false;
      if (search && !p.name.toLowerCase().includes(search.toLowerCase()) && !p.category.toLowerCase().includes(search.toLowerCase())) return false;
      return true;
    });
  }, [products, category, search]);

  const openAdd = () => {
    setEditing(null);
    setName('');
    setCat('Brass lamps');
    setPrice(1500);
    setStock(20);
    setDiscountLimitPct(10);
    setMinMarginPct(25);
    setApprovedText('Handcrafted in Madurai workshop');
    setProhibitedText('antique certified');
    setFormOpen(true);
  };

  const openEdit = (p: Product) => {
    setEditing(p);
    setName(p.name);
    setCat(p.category);
    setPrice(p.price);
    setStock(p.stock);
    setDiscountLimitPct(p.discountLimitPct);
    setMinMarginPct(p.minMarginPct);
    setApprovedText(p.approvedClaims.join(', '));
    setProhibitedText(p.prohibitedClaims.join(', '));
    setFormOpen(true);
  };

  const handleSave = () => {
    if (!name.trim()) {
      toast({ title: 'Product name is required', variant: 'destructive' });
      return;
    }
    const payload = {
      name: name.trim(),
      category: cat.trim() || 'General',
      price: Number(price),
      stock: Number(stock),
      discountLimitPct: Number(discountLimitPct),
      minMarginPct: Number(minMarginPct),
      approvedClaims: approvedText.split(',').map((s) => s.trim()).filter(Boolean),
      prohibitedClaims: prohibitedText.split(',').map((s) => s.trim()).filter(Boolean),
      active: editing ? editing.active : true,
    };

    if (editing) {
      updateProduct.mutate(
        { id: editing.id, patch: payload },
        {
          onSuccess: () => {
            setFormOpen(false);
            toast({ title: 'Product updated', description: `${payload.name} updated in catalogue.` });
          },
        }
      );
    } else {
      createProduct.mutate(payload, {
        onSuccess: () => {
          setFormOpen(false);
          toast({ title: 'Product added', description: `${payload.name} added to grounded catalogue.` });
        },
      });
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Product Catalogue"
        description="Single source of truth for pricing, stock, margins, and claim verification across Content Studio and Follow-ups."
        actions={<Button onClick={openAdd}><Plus className="h-4 w-4" /> Add product</Button>}
      />

      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-4">
        <StatCard label="Total products" value={String(products?.length ?? 0)} loading={isLoading} icon={<Package className="h-3.5 w-3.5" />} tone="primary" />
        <StatCard label="Active items" value={String((products ?? []).filter((p) => p.active).length)} loading={isLoading} icon={<CheckCircle2 className="h-3.5 w-3.5" />} tone="success" />
        <StatCard label="Out of stock" value={String((products ?? []).filter((p) => p.stock === 0).length)} loading={isLoading} icon={<AlertCircle className="h-3.5 w-3.5" />} tone="danger" />
        <StatCard label="Categories" value={String(categories.length)} loading={isLoading} icon={<Layers className="h-3.5 w-3.5" />} />
      </div>

      <SectionCard
        title="Catalogue items"
        noPadding
        actions={
          <div className="flex flex-wrap gap-2">
            <div className="relative">
              <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-muted-foreground" />
              <Input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search products…"
                className="h-8 w-44 pl-8 pr-7 text-xs"
              />
              {search && (
                <button
                  type="button"
                  onClick={() => setSearch('')}
                  aria-label="Clear product search"
                  className="absolute right-2 top-2 text-muted-foreground hover:text-foreground"
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              )}
            </div>
            <Select value={category} onValueChange={setCategory}>
              <SelectTrigger className="h-8 w-36 text-xs"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All categories</SelectItem>
                {categories.map((c) => <SelectItem key={c} value={c}>{c}</SelectItem>)}
              </SelectContent>
            </Select>
          </div>
        }
      >
        {isLoading && <div className="p-5"><Skeleton className="h-44 w-full" /></div>}
        {!isLoading && filtered.length === 0 ? (
          <EmptyState
            icon={<Package className="h-5 w-5" />}
            title="No matching products"
            description="Adjust your search or category filter, or add a new product to the catalogue."
            action={<Button size="sm" variant="outline" onClick={() => { setSearch(''); setCategory('all'); }}>Reset filters</Button>}
          />
        ) : (
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Product</TableHead>
                  <TableHead>Price</TableHead>
                  <TableHead>Stock</TableHead>
                  <TableHead>Limits</TableHead>
                  <TableHead>Approved / Prohibited claims</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead />
                </TableRow>
              </TableHeader>
              <TableBody>
                {filtered.map((p) => (
                  <TableRow key={p.id}>
                    <TableCell>
                      <p className="font-semibold text-foreground">{p.name}</p>
                      <span className="text-xs text-muted-foreground">{p.category}</span>
                    </TableCell>
                    <TableCell className="font-medium tabular-nums">{formatINR(p.price)}</TableCell>
                    <TableCell className="tabular-nums">
                      {p.stock === 0 ? (
                        <StatusBadge variant="danger" label="Out of stock" withIcon={false} />
                      ) : (
                        <span className="font-medium">{p.stock}</span>
                      )}
                    </TableCell>
                    <TableCell className="text-xs tabular-nums text-muted-foreground">
                      Max disc: <strong className="text-foreground">{p.discountLimitPct}%</strong>
                      <br />
                      Min margin: <strong className="text-foreground">{p.minMarginPct}%</strong>
                    </TableCell>
                    <TableCell className="text-xs max-w-xs space-y-0.5">
                      <p className="text-success truncate">✓ {p.approvedClaims.join(', ')}</p>
                      <p className="text-danger truncate">✕ {p.prohibitedClaims.join(', ')}</p>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-2">
                        <Switch
                          checked={p.active}
                          onCheckedChange={(v) => updateProduct.mutate({ id: p.id, patch: { active: v } })}
                          aria-label={`Toggle ${p.name} active`}
                        />
                        <StatusBadge variant={p.active ? 'success' : 'neutral'} label={p.active ? 'Active' : 'Inactive'} />
                      </div>
                    </TableCell>
                    <TableCell className="text-right whitespace-nowrap">
                      <Button size="sm" variant="ghost" onClick={() => setDrawerProduct(p)} aria-label={`View ${p.name}`}>
                        <Eye className="h-3.5 w-3.5" />
                      </Button>
                      <Button size="sm" variant="ghost" onClick={() => openEdit(p)} aria-label={`Edit ${p.name}`}>
                        <Edit3 className="h-3.5 w-3.5" />
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </SectionCard>

      <Sheet open={!!drawerProduct} onOpenChange={(o) => !o && setDrawerProduct(null)}>
        <SheetContent>
          <SheetHeader><SheetTitle>{drawerProduct?.name}</SheetTitle></SheetHeader>
          {drawerProduct && (
            <div className="mt-5 space-y-4 text-sm">
              <div className="flex gap-2">
                <Badge variant="outline">{drawerProduct.category}</Badge>
                <StatusBadge variant={drawerProduct.active ? 'success' : 'neutral'} label={drawerProduct.active ? 'Active' : 'Inactive'} />
              </div>
              <div className="grid grid-cols-2 gap-3 rounded-xl border border-border/80 bg-muted/25 p-3.5 text-xs">
                <div><span className="text-muted-foreground">Price</span><p className="mt-0.5 font-semibold text-base tabular-nums">{formatINR(drawerProduct.price)}</p></div>
                <div><span className="text-muted-foreground">Stock</span><p className="mt-0.5 font-semibold text-base tabular-nums">{drawerProduct.stock}</p></div>
                <div><span className="text-muted-foreground">Discount limit</span><p className="mt-0.5 font-semibold tabular-nums">{drawerProduct.discountLimitPct}%</p></div>
                <div><span className="text-muted-foreground">Minimum margin</span><p className="mt-0.5 font-semibold tabular-nums">{drawerProduct.minMarginPct}%</p></div>
              </div>
              <div className="rounded-xl border border-success/25 bg-success/5 p-3.5">
                <p className="text-xs font-semibold text-success mb-1.5">Approved claims</p>
                <ul className="list-disc pl-4 text-xs space-y-1 text-foreground/90">{drawerProduct.approvedClaims.map((c) => <li key={c}>{c}</li>)}</ul>
              </div>
              <div className="rounded-xl border border-danger/25 bg-danger/5 p-3.5">
                <p className="text-xs font-semibold text-danger mb-1.5">Prohibited claims</p>
                <ul className="list-disc pl-4 text-xs space-y-1 text-foreground/90">{drawerProduct.prohibitedClaims.map((c) => <li key={c}>{c}</li>)}</ul>
              </div>
            </div>
          )}
        </SheetContent>
      </Sheet>

      <Dialog open={formOpen} onOpenChange={setFormOpen}>
        <DialogContent>
          <DialogHeader><DialogTitle>{editing ? 'Edit product' : 'Add product'}</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5"><Label>Product name</Label><Input value={name} onChange={(e) => setName(e.target.value)} /></div>
              <div className="space-y-1.5"><Label>Category</Label><Input value={cat} onChange={(e) => setCat(e.target.value)} /></div>
            </div>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              <div className="space-y-1.5"><Label>Price (₹)</Label><Input type="number" value={price} onChange={(e) => setPrice(Number(e.target.value))} /></div>
              <div className="space-y-1.5"><Label>Stock</Label><Input type="number" value={stock} onChange={(e) => setStock(Number(e.target.value))} /></div>
              <div className="space-y-1.5"><Label>Max disc %</Label><Input type="number" value={discountLimitPct} onChange={(e) => setDiscountLimitPct(Number(e.target.value))} /></div>
              <div className="space-y-1.5"><Label>Min margin %</Label><Input type="number" value={minMarginPct} onChange={(e) => setMinMarginPct(Number(e.target.value))} /></div>
            </div>
            <div className="space-y-1.5"><Label>Approved claims (comma-separated)</Label><Textarea rows={2} value={approvedText} onChange={(e) => setApprovedText(e.target.value)} /></div>
            <div className="space-y-1.5"><Label>Prohibited claims (comma-separated)</Label><Textarea rows={2} value={prohibitedText} onChange={(e) => setProhibitedText(e.target.value)} /></div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setFormOpen(false)}>Cancel</Button>
            <Button onClick={handleSave}>Save product</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
