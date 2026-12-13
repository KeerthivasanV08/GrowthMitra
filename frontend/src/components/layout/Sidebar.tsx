import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, Users, BrainCircuit, MessageSquareDiff, PenTool, CalendarDays,
  Megaphone, BarChart3, Package, Fingerprint, ShieldCheck, Sparkles, Settings, ChevronLeft, Sprout,
} from 'lucide-react';
import { useState } from 'react';
import { cn } from '@/lib/utils';
import { useApp } from '@/context/AppContext';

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

function NavSection({ title, items, collapsed }: { title: string; items: NavItem[]; collapsed: boolean }) {
  const { t } = useApp();
  return (
    <div className="px-2">
      {!collapsed && (
        <p className="px-3 pt-4 pb-1 text-[11px] font-medium uppercase tracking-wider text-muted-foreground">{title}</p>
      )}
      {collapsed && <div className="my-2 border-t border-border mx-2" />}
      <ul className="space-y-0.5">
        {items.map((item) => (
          <li key={item.to}>
            <NavLink
              to={item.to}
              title={collapsed ? t(item.labelKey) : undefined}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-accent text-primary'
                    : 'text-muted-foreground hover:bg-accent/60 hover:text-foreground',
                  collapsed && 'justify-center px-2'
                )
              }
            >
              <item.icon className="h-4 w-4 shrink-0" aria-hidden />
              {!collapsed && <span className="truncate">{t(item.labelKey)}</span>}
            </NavLink>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function Sidebar() {
  const [collapsed, setCollapsed] = useState(false);
  const { t } = useApp();
  return (
    <aside
      className={cn(
        'sticky top-0 hidden h-screen shrink-0 flex-col border-r border-border bg-card md:flex',
        collapsed ? 'w-16' : 'w-60'
      )}
    >
      <div className="flex h-14 items-center gap-2 border-b border-border px-4">
        <Sprout className="h-6 w-6 text-primary" aria-hidden />
        {!collapsed && <span className="text-base font-semibold">GrowthMitra</span>}
      </div>
      <nav className="flex-1 overflow-y-auto py-2" aria-label="Main navigation">
        <NavSection title={t('nav.overview')} items={overview} collapsed={collapsed} />
        <NavSection title={t('nav.growth')} items={growth} collapsed={collapsed} />
        <NavSection title={t('nav.business')} items={business} collapsed={collapsed} />
        <NavSection title={t('nav.assistant')} items={assistant} collapsed={collapsed} />
        <NavSection title={t('nav.system')} items={system} collapsed={collapsed} />
      </nav>
      <button
        onClick={() => setCollapsed((c) => !c)}
        className="flex items-center justify-center gap-2 border-t border-border py-2 text-xs text-muted-foreground hover:text-foreground"
        aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
      >
        <ChevronLeft className={cn('h-4 w-4 transition-transform', collapsed && 'rotate-180')} aria-hidden />
        {!collapsed && 'Collapse'}
      </button>
    </aside>
  );
}

export function MobileNav() {
  const { t } = useApp();
  const items: NavItem[] = [
    ...overview, ...growth.slice(0, 4), { to: '/compliance', labelKey: 'nav.compliance', icon: ShieldCheck },
  ];
  return (
    <nav className="fixed inset-x-0 bottom-0 z-40 flex justify-around border-t border-border bg-card md:hidden" aria-label="Mobile navigation">
      {items.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          className={({ isActive }) =>
            cn('flex flex-col items-center gap-0.5 px-1 py-2 text-[10px] font-medium', isActive ? 'text-primary' : 'text-muted-foreground')
          }
        >
          <item.icon className="h-4 w-4" aria-hidden />
          {t(item.labelKey).split(' ')[0]}
        </NavLink>
      ))}
    </nav>
  );
}
