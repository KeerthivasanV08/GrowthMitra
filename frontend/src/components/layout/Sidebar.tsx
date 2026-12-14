import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Users,
  BrainCircuit,
  MessageSquareDiff,
  PenTool,
  CalendarDays,
  Megaphone,
  BarChart3,
  Package,
  Fingerprint,
  ShieldCheck,
  Sparkles,
  Settings,
  ChevronLeft,
  Sprout,
  Menu,
} from 'lucide-react';
import { useState } from 'react';
import { cn } from '@/lib/utils';
import { useApp } from '@/context/AppContext';
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetTrigger } from '@/components/ui/sheet';

interface NavItem {
  to: string;
  labelKey: string;
  icon: typeof LayoutDashboard;
}

const overview: NavItem[] = [{ to: '/dashboard', labelKey: 'nav.today', icon: LayoutDashboard }];

const growth: NavItem[] = [
  { to: '/leads', labelKey: 'nav.leads', icon: Users },
  { to: '/intelligence', labelKey: 'nav.intelligence', icon: BrainCircuit },
  { to: '/follow-ups', labelKey: 'nav.followups', icon: MessageSquareDiff },
  { to: '/content', labelKey: 'nav.content', icon: PenTool },
  { to: '/planner', labelKey: 'nav.planner', icon: CalendarDays },
  { to: '/campaigns', labelKey: 'nav.campaigns', icon: Megaphone },
  { to: '/analytics', labelKey: 'nav.analytics', icon: BarChart3 },
];

const business: NavItem[] = [
  { to: '/catalogue', labelKey: 'nav.catalogue', icon: Package },
  { to: '/brand', labelKey: 'nav.brand', icon: Fingerprint },
  { to: '/compliance', labelKey: 'nav.compliance', icon: ShieldCheck },
];

const assistant: NavItem[] = [{ to: '/copilot', labelKey: 'nav.copilot', icon: Sparkles }];
const system: NavItem[] = [{ to: '/settings', labelKey: 'nav.settings', icon: Settings }];

function NavSection({
  title,
  items,
  collapsed,
  onNavigate,
}: {
  title: string;
  items: NavItem[];
  collapsed: boolean;
  onNavigate?: () => void;
}) {
  const { t } = useApp();
  return (
    <div className="px-2.5">
      {!collapsed ? (
        <p className="px-3 pt-4 pb-1.5 text-[10.5px] font-semibold uppercase tracking-[0.07em] text-muted-foreground/80">
          {title}
        </p>
      ) : (
        <div className="mx-2 my-2 border-t border-border/70" />
      )}
      <ul className="space-y-0.5">
        {items.map((item) => (
          <li key={item.to}>
            <NavLink
              to={item.to}
              onClick={onNavigate}
              title={collapsed ? t(item.labelKey) : undefined}
              className={({ isActive }) =>
                cn(
                  'group relative flex items-center gap-3 rounded-lg px-3 py-2 text-[13.5px] font-medium transition-all duration-150',
                  isActive
                    ? 'bg-primary/10 text-primary shadow-sm ring-1 ring-primary/15'
                    : 'text-muted-foreground hover:bg-muted/70 hover:text-foreground',
                  collapsed && 'justify-center px-2'
                )
              }
            >
              {({ isActive }) => (
                <>
                  <item.icon
                    className={cn(
                      'h-4 w-4 shrink-0 transition-colors',
                      isActive ? 'text-primary' : 'text-muted-foreground/80 group-hover:text-foreground'
                    )}
                    aria-hidden
                  />
                  {!collapsed && <span className="truncate">{t(item.labelKey)}</span>}
                </>
              )}
            </NavLink>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function BrandLogo({ collapsed = false }: { collapsed?: boolean }) {
  return (
    <div className="flex items-center gap-2.5">
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-gradient-to-br from-amber-400 to-amber-700 text-white shadow-sm dark:from-zinc-200 dark:to-zinc-500 dark:text-zinc-900">
        <Sprout className="h-4.5 w-4.5" aria-hidden />
      </div>
      {!collapsed && (
        <div className="min-w-0">
          <span className="block text-[15px] font-semibold tracking-tight text-foreground leading-none">
            GrowthMitra
          </span>
          <span className="mt-0.5 block text-[10px] font-medium text-muted-foreground leading-none">
            MSME Growth OS
          </span>
        </div>
      )}
    </div>
  );
}

export function Sidebar() {
  const [collapsed, setCollapsed] = useState(false);
  const { t } = useApp();
  return (
    <aside
      className={cn(
        'sticky top-0 hidden h-screen shrink-0 flex-col border-r border-border/85 bg-card/95 backdrop-blur-sm transition-[width] duration-200 ease-out md:flex',
        collapsed ? 'w-[68px]' : 'w-60'
      )}
    >
      <div
        className={cn(
          'flex h-14 items-center border-b border-border/80 px-4',
          collapsed && 'justify-center px-2'
        )}
      >
        <BrandLogo collapsed={collapsed} />
      </div>
      <nav className="flex-1 overflow-y-auto py-2" aria-label="Main navigation">
        <NavSection title={t('nav.overview')} items={overview} collapsed={collapsed} />
        <NavSection title={t('nav.growth')} items={growth} collapsed={collapsed} />
        <NavSection title={t('nav.business')} items={business} collapsed={collapsed} />
        <NavSection title={t('nav.assistant')} items={assistant} collapsed={collapsed} />
        <NavSection title={t('nav.system')} items={system} collapsed={collapsed} />
      </nav>
      <button
        type="button"
        onClick={() => setCollapsed((c) => !c)}
        className="flex h-10 items-center justify-center gap-2 border-t border-border/80 px-3 text-xs font-medium text-muted-foreground transition-colors hover:bg-muted/50 hover:text-foreground"
        aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
      >
        <ChevronLeft className={cn('h-4 w-4 transition-transform duration-200', collapsed && 'rotate-180')} aria-hidden />
        {!collapsed && <span>Collapse</span>}
      </button>
    </aside>
  );
}

export function MobileNavDrawer({ trigger }: { trigger: React.ReactNode }) {
  const [open, setOpen] = useState(false);
  const { t } = useApp();
  const close = () => setOpen(false);
  return (
    <Sheet open={open} onOpenChange={setOpen}>
      <SheetTrigger asChild>{trigger}</SheetTrigger>
      <SheetContent side="left" className="flex w-72 flex-col p-0">
        <SheetHeader className="border-b border-border/80 px-4 py-3.5 text-left">
          <SheetTitle>
            <BrandLogo />
          </SheetTitle>
        </SheetHeader>
        <nav className="flex-1 overflow-y-auto py-2" aria-label="Mobile full navigation">
          <NavSection title={t('nav.overview')} items={overview} collapsed={false} onNavigate={close} />
          <NavSection title={t('nav.growth')} items={growth} collapsed={false} onNavigate={close} />
          <NavSection title={t('nav.business')} items={business} collapsed={false} onNavigate={close} />
          <NavSection title={t('nav.assistant')} items={assistant} collapsed={false} onNavigate={close} />
          <NavSection title={t('nav.system')} items={system} collapsed={false} onNavigate={close} />
        </nav>
      </SheetContent>
    </Sheet>
  );
}

export function MobileNav() {
  const { t } = useApp();
  const items: NavItem[] = [
    ...overview,
    growth[0], // Leads
    growth[2], // Follow-ups
    growth[3], // Content
  ];
  return (
    <nav
      className="fixed inset-x-0 bottom-0 z-40 flex items-center justify-around border-t border-border/85 bg-card/95 px-1 pb-safe backdrop-blur-md md:hidden"
      aria-label="Mobile navigation"
    >
      {items.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          className={({ isActive }) =>
            cn(
              'flex flex-1 flex-col items-center gap-0.5 py-2 text-[10.5px] font-medium transition-colors',
              isActive ? 'text-primary' : 'text-muted-foreground hover:text-foreground'
            )
          }
        >
          <item.icon className="h-4 w-4" aria-hidden />
          <span className="truncate max-w-[68px]">{t(item.labelKey).split(' ')[0]}</span>
        </NavLink>
      ))}
      <MobileNavDrawer
        trigger={
          <button
            type="button"
            className="flex flex-1 flex-col items-center gap-0.5 py-2 text-[10.5px] font-medium text-muted-foreground transition-colors hover:text-foreground"
            aria-label="Open all navigation links"
          >
            <Menu className="h-4 w-4" aria-hidden />
            <span>More</span>
          </button>
        }
      />
    </nav>
  );
}
