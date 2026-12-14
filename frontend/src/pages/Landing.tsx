import { Link } from 'react-router-dom';
import { useTheme } from 'next-themes';
import {
  ArrowDown,
  ArrowRight,
  BarChart3,
  Check,
  ChevronDown,
  Languages,
  Moon,
  ShieldCheck,
  Sparkles,
  Sun,
  Users,
} from 'lucide-react';
import { useApp, UI_LANGUAGES } from '@/context/AppContext';
import { BrandLogo } from '@/components/layout/Sidebar';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';

const highlights = [
  { icon: Users, value: '18', label: 'Leads in one clear view' },
  { icon: ShieldCheck, value: 'Consent-first', label: 'Thoughtful customer communication' },
  { icon: BarChart3, value: 'One workspace', label: 'From enquiry to repeat business' },
];

const capabilities = [
  {
    icon: Users,
    title: 'Know every opportunity',
    description: 'Bring customer enquiries, intent, and follow-up history together in one calm workspace.',
    href: '/leads',
    link: 'Explore leads',
  },
  {
    icon: Sparkles,
    title: 'Make your next move clear',
    description: 'Get practical recommendations shaped around your customers and business priorities.',
    href: '/intelligence',
    link: 'Explore insights',
  },
  {
    icon: ShieldCheck,
    title: 'Grow with customer trust',
    description: 'Keep consent, quiet hours, and owner review close to every customer conversation.',
    href: '/compliance',
    link: 'Explore safeguards',
  },
];

export default function Landing() {
  const { lang, setLang } = useApp();
  const { theme, setTheme } = useTheme();
  const isDark = theme === 'dark';

  return (
    <div className="landing-page relative isolate min-h-screen overflow-hidden bg-background text-foreground">
      {isDark && <div className="landing-aurora" aria-hidden="true" />}
      {!isDark && <div className="landing-spotlight" aria-hidden="true" />}
      <header className="relative z-10 mx-auto flex h-[72px] max-w-7xl items-center justify-between px-5 sm:px-8">
        <Link to="/" aria-label="GrowthMitra home" className="rounded-lg">
          <BrandLogo />
        </Link>

        <nav className="hidden items-center gap-8 md:flex" aria-label="Landing page navigation">
          <a className="landing-nav-link" href="#how-it-helps">How it helps</a>
          <a className="landing-nav-link" href="#built-for-trust">Built for trust</a>
        </nav>

        <div className="flex items-center gap-1.5 sm:gap-2">
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="sm" className="h-9 gap-1.5 px-2.5 text-muted-foreground" aria-label="Select interface language">
                <Languages className="h-4 w-4" aria-hidden />
                <span className="hidden text-xs font-medium sm:inline">
                  {UI_LANGUAGES.find((item) => item.value === lang)?.native}
                </span>
                <ChevronDown className="hidden h-3 w-3 sm:block" aria-hidden />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-48">
              <DropdownMenuLabel className="text-xs font-medium text-muted-foreground">Interface language</DropdownMenuLabel>
              <DropdownMenuSeparator />
              {UI_LANGUAGES.map((item) => (
                <DropdownMenuItem
                  key={item.value}
                  onClick={() => setLang(item.value)}
                  className="flex items-center justify-between"
                >
                  <span className="flex items-center gap-2">
                    <span className="font-medium">{item.native}</span>
                    <span className="text-xs text-muted-foreground">{item.label}</span>
                  </span>
                  {item.value === lang && <Check className="h-3.5 w-3.5 text-primary" />}
                </DropdownMenuItem>
              ))}
            </DropdownMenuContent>
          </DropdownMenu>
          <Button
            variant="ghost"
            size="icon"
            className="h-9 w-9 text-muted-foreground"
            onClick={() => setTheme(isDark ? 'light' : 'dark')}
            aria-label={isDark ? 'Switch to light theme' : 'Switch to dark theme'}
            title={isDark ? 'Switch to light theme' : 'Switch to dark theme'}
          >
            {isDark ? <Sun className="h-4 w-4" aria-hidden /> : <Moon className="h-4 w-4" aria-hidden />}
          </Button>
          <Button asChild size="sm" className="ml-1 hidden rounded-lg px-4 sm:inline-flex">
            <Link to="/dashboard">Open workspace <ArrowRight className="h-3.5 w-3.5" /></Link>
          </Button>
        </div>
      </header>

      <main className="relative z-[1]">
        <section className="landing-hero relative mx-auto grid max-w-7xl items-center gap-12 px-5 pb-16 pt-12 sm:px-8 sm:pb-24 sm:pt-16 lg:grid-cols-[1.05fr_0.95fr] lg:gap-8 lg:pt-20">
          <div className="landing-reveal relative z-[1]">
            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-primary/15 bg-card/70 px-3 py-1.5 text-xs font-medium text-muted-foreground shadow-sm backdrop-blur">
              <span className="h-1.5 w-1.5 rounded-full bg-primary" />
              A clearer way to grow your business
            </div>
            <h1 className="max-w-2xl text-[clamp(2.7rem,6.1vw,5rem)] font-semibold leading-[1.04] tracking-[-0.055em] text-foreground">
              Good work deserves
              <span className="landing-heading-accent block">room to grow.</span>
            </h1>
            <p className="mt-6 max-w-xl text-base leading-7 text-muted-foreground sm:text-lg sm:leading-8">
              Meet GrowthMitra — one thoughtful workspace to care for customer enquiries, keep follow-ups on track, and see what is moving your business forward.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-3">
              <Button asChild size="lg" className="h-11 rounded-lg px-5 shadow-md shadow-primary/15">
                <Link to="/dashboard">Explore your workspace <ArrowRight className="h-4 w-4" /></Link>
              </Button>
              <a href="#how-it-helps" className="inline-flex h-11 items-center gap-2 rounded-lg px-4 text-sm font-medium text-muted-foreground transition-colors hover:bg-accent/70 hover:text-foreground">
                See what you can do <ArrowDown className="h-3.5 w-3.5" />
              </a>
            </div>
            <div className="mt-9 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs text-muted-foreground">
              <span className="inline-flex items-center gap-1.5"><Check className="h-3.5 w-3.5 text-primary" /> Made for growing businesses</span>
              <span className="inline-flex items-center gap-1.5"><Check className="h-3.5 w-3.5 text-primary" /> Customer trust comes first</span>
            </div>
          </div>

          <div className="landing-reveal landing-reveal-later relative mx-auto w-full max-w-[530px] lg:ml-auto">
            <div className="landing-orbit landing-orbit-one" />
            <div className="landing-orbit landing-orbit-two" />
            <div className="landing-preview relative z-[1] rounded-2xl border border-border/80 bg-card/90 p-4 shadow-[0_26px_80px_-34px_hsl(var(--foreground)/0.28)] backdrop-blur sm:p-5">
              <div className="flex items-center justify-between border-b border-border/70 pb-4">
                <div>
                  <p className="text-[11px] font-medium uppercase tracking-[0.12em] text-muted-foreground">Today at a glance</p>
                  <p className="mt-1 text-sm font-semibold">Your business, in focus</p>
                </div>
                <span className="rounded-full bg-primary/10 px-2.5 py-1 text-[10px] font-semibold text-primary">WORKSPACE</span>
              </div>
              <div className="grid grid-cols-3 gap-2.5 py-4">
                <div className="landing-stat">
                  <span className="text-[10px] text-muted-foreground">New enquiries</span>
                  <strong>05</strong>
                  <span className="landing-stat-note">Ready to review</span>
                </div>
                <div className="landing-stat">
                  <span className="text-[10px] text-muted-foreground">High intent</span>
                  <strong>06</strong>
                  <span className="landing-stat-note">Worth a closer look</span>
                </div>
                <div className="landing-stat">
                  <span className="text-[10px] text-muted-foreground">Follow-ups</span>
                  <strong>03</strong>
                  <span className="landing-stat-note">Awaiting approval</span>
                </div>
              </div>
              <div className="rounded-xl border border-border/70 bg-background/80 p-4">
                <div className="mb-4 flex items-center justify-between gap-3">
                  <div>
                    <p className="text-xs font-semibold">A steady path forward</p>
                    <p className="mt-1 text-[10px] text-muted-foreground">Enquiries moving through your pipeline</p>
                  </div>
                  <BarChart3 className="h-4 w-4 text-primary" aria-hidden />
                </div>
                <div className="flex h-[106px] items-end gap-2 border-b border-border/70 px-1">
                  {[38, 55, 45, 70, 61, 84, 74, 96, 78, 100, 86, 112].map((height, index) => (
                    <span
                      key={index}
                      className="landing-chart-bar flex-1 rounded-t-[4px] bg-primary/75"
                      style={{ height: `${height}px`, animationDelay: `${index * 45}ms` }}
                    />
                  ))}
                </div>
                <div className="mt-2 flex justify-between text-[9px] text-muted-foreground">
                  <span>Week 1</span><span>Week 2</span><span>Week 3</span><span>Week 4</span>
                </div>
              </div>
              <div className="mt-3 flex items-center gap-2.5 rounded-xl bg-primary/[0.07] px-3.5 py-3">
                <span className="flex h-7 w-7 items-center justify-center rounded-full bg-primary/10 text-primary">
                  <ShieldCheck className="h-3.5 w-3.5" aria-hidden />
                </span>
                <p className="text-[11px] leading-relaxed text-muted-foreground">
                  Every customer touchpoint stays guided by consent and your approval.
                </p>
              </div>
            </div>
            <div className="landing-float absolute -bottom-5 -left-4 z-[2] hidden items-center gap-2 rounded-xl border border-border/75 bg-card px-3 py-2.5 shadow-lg sm:flex">
              <span className="flex h-7 w-7 items-center justify-center rounded-full bg-primary/10 text-primary"><Sparkles className="h-3.5 w-3.5" /></span>
              <span className="text-[11px] font-medium">Know what to do next</span>
            </div>
          </div>
        </section>

        <section className="mx-auto max-w-7xl px-5 pb-16 sm:px-8 sm:pb-20" aria-label="Workspace highlights">
          <div className="landing-highlights grid gap-3 rounded-2xl border border-border/70 bg-card/70 p-4 shadow-sm sm:grid-cols-3 sm:p-5">
            {highlights.map(({ icon: Icon, value, label }, index) => (
              <div className="flex items-center gap-3.5 px-2 py-2 sm:px-4" key={value}>
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">
                  <Icon className="h-[18px] w-[18px]" aria-hidden />
                </span>
                <div>
                  <p className="text-sm font-semibold">{value}</p>
                  <p className="mt-0.5 text-xs text-muted-foreground">{label}</p>
                </div>
                {index < highlights.length - 1 && <span className="ml-auto hidden h-8 border-r border-border/70 sm:block" />}
              </div>
            ))}
          </div>
        </section>

        <section id="how-it-helps" className="mx-auto max-w-7xl scroll-mt-8 px-5 pb-20 sm:px-8 sm:pb-24">
          <div className="mb-8 flex flex-col gap-3 sm:mb-10 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="mb-2 text-[11px] font-semibold uppercase tracking-[0.15em] text-primary">A little more clarity, every day</p>
              <h2 className="max-w-xl text-2xl font-semibold tracking-[-0.035em] sm:text-3xl">Everything important, working together.</h2>
            </div>
            <p className="max-w-sm text-sm leading-6 text-muted-foreground">
              Less switching between tools. More time for the work and people that matter.
            </p>
          </div>
          <div className="grid gap-3.5 md:grid-cols-3">
            {capabilities.map(({ icon: Icon, title, description, href, link }, index) => (
              <article className="landing-capability group rounded-2xl border border-border/75 bg-card p-5 transition-all duration-200 hover:-translate-y-1 hover:border-primary/25 hover:shadow-card-hover sm:p-6" key={title} style={{ animationDelay: `${index * 90}ms` }}>
                <span className="mb-8 flex h-10 w-10 items-center justify-center rounded-xl bg-primary/10 text-primary transition-transform duration-200 group-hover:scale-105">
                  <Icon className="h-[18px] w-[18px]" aria-hidden />
                </span>
                <h3 className="text-base font-semibold">{title}</h3>
                <p className="mt-2.5 min-h-[66px] text-sm leading-6 text-muted-foreground">{description}</p>
                <Link className="mt-5 inline-flex items-center gap-1.5 text-xs font-semibold text-primary" to={href}>
                  {link}<ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" aria-hidden />
                </Link>
              </article>
            ))}
          </div>
        </section>

        <section id="built-for-trust" className="mx-auto max-w-7xl scroll-mt-8 px-5 pb-20 sm:px-8 sm:pb-24">
          <div className="landing-trust relative overflow-hidden rounded-2xl border border-primary/15 px-6 py-7 sm:px-9 sm:py-9">
            <div className="relative flex flex-col gap-5 sm:flex-row sm:items-center sm:justify-between">
              <div className="max-w-xl">
                <p className="mb-2 text-[11px] font-semibold uppercase tracking-[0.15em] text-primary">Made for the long run</p>
                <h2 className="text-xl font-semibold tracking-[-0.03em] sm:text-2xl">Growth that feels thoughtful, not overwhelming.</h2>
                <p className="mt-2 text-sm leading-6 text-muted-foreground">Your customers stay at the centre, with useful insights and clear guardrails supporting every next step.</p>
              </div>
              <Button asChild size="lg" className="h-11 w-fit shrink-0 rounded-lg px-5">
                <Link to="/dashboard">Step into GrowthMitra <ArrowRight className="h-4 w-4" /></Link>
              </Button>
            </div>
          </div>
        </section>
      </main>

      <footer className="relative z-[1] border-t border-border/70">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 px-5 py-5 text-xs text-muted-foreground sm:flex-row sm:items-center sm:justify-between sm:px-8">
          <BrandLogo />
          <span>Thoughtful tools for everyday business growth.</span>
          <Link to="/dashboard" className="inline-flex items-center gap-1.5 font-medium text-foreground hover:text-primary">
            Open workspace <ArrowRight className="h-3.5 w-3.5" aria-hidden />
          </Link>
        </div>
      </footer>
    </div>
  );
}
