import { Bell, Check, Languages, Menu, Moon, Search, Settings2, ShieldAlert, MessageSquareDiff, Sun, User, X } from 'lucide-react';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTheme } from 'next-themes';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Badge } from '@/components/ui/badge';
import { UI_LANGUAGES, useApp } from '@/context/AppContext';
import { demoBusiness } from '@/data/demoData';
import { initials } from '@/lib/format';
import { BrandLogo, MobileNavDrawer } from './Sidebar';

export function Topbar() {
  const { lang, setLang } = useApp();
  const { theme, setTheme } = useTheme();
  const navigate = useNavigate();
  const [query, setQuery] = useState('');
  const isDark = theme === 'dark';

  const handleSearchKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      const q = query.trim();
      navigate(q ? `/leads?q=${encodeURIComponent(q)}` : '/leads');
    }
  };

  return (
    <header className="sticky top-0 z-30 flex h-14 items-center gap-3 border-b border-border/80 bg-card/85 px-4 backdrop-blur-md sm:px-6">
      <div className="flex items-center gap-2 md:hidden">
        <MobileNavDrawer
          trigger={
            <Button variant="ghost" size="icon" className="h-8 w-8" aria-label="Open navigation menu">
              <Menu className="h-4 w-4" />
            </Button>
          }
        />
        <BrandLogo />
      </div>

      <div className="relative hidden min-w-0 flex-1 items-center sm:flex sm:max-w-md">
        <Search className="pointer-events-none absolute left-3 h-4 w-4 shrink-0 text-muted-foreground" aria-hidden />
        <Input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleSearchKeyDown}
          placeholder="Search leads by name, craft, or city…"
          className="h-9 w-full border-border/60 bg-muted/50 pl-9 pr-16 text-sm shadow-none focus-visible:bg-card"
          aria-label="Search leads"
        />
        {query ? (
          <button
            type="button"
            onClick={() => setQuery('')}
            aria-label="Clear search"
            className="absolute right-2.5 rounded p-0.5 text-muted-foreground hover:bg-muted hover:text-foreground"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        ) : (
          <kbd className="pointer-events-none absolute right-2.5 hidden rounded border border-border/80 bg-card px-1.5 py-0.5 font-mono text-[10px] font-medium text-muted-foreground lg:inline-block">
            Enter ↵
          </kbd>
        )}
      </div>

      <div className="ml-auto flex items-center gap-2">
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="sm" className="h-8 gap-1.5 px-2.5 text-muted-foreground hover:text-foreground" aria-label="Select interface language">
              <Languages className="h-4 w-4" aria-hidden />
              <span className="hidden text-xs font-medium sm:inline">
                {UI_LANGUAGES.find((l) => l.value === lang)?.native}
              </span>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-48">
            <DropdownMenuLabel className="text-xs font-medium text-muted-foreground">Interface language</DropdownMenuLabel>
            <DropdownMenuSeparator />
            {UI_LANGUAGES.map((l) => (
              <DropdownMenuItem
                key={l.value}
                onClick={() => setLang(l.value)}
                className="flex items-center justify-between"
              >
                <span className="flex items-center gap-2">
                  <span className="font-medium">{l.native}</span>
                  <span className="text-xs text-muted-foreground">{l.label}</span>
                </span>
                {l.value === lang && <Check className="h-3.5 w-3.5 text-primary" />}
              </DropdownMenuItem>
            ))}
          </DropdownMenuContent>
        </DropdownMenu>

        <Button
          variant="ghost"
          size="icon"
          className="h-8 w-8 text-muted-foreground hover:text-foreground"
          onClick={() => setTheme(isDark ? 'light' : 'dark')}
          aria-label={isDark ? 'Switch to light theme' : 'Switch to dark theme'}
          title={isDark ? 'Switch to light theme' : 'Switch to dark theme'}
        >
          {isDark ? <Sun className="h-4 w-4" aria-hidden /> : <Moon className="h-4 w-4" aria-hidden />}
        </Button>

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon" aria-label="Notifications" className="relative h-8 w-8 text-muted-foreground hover:text-foreground">
              <Bell className="h-4 w-4" aria-hidden />
              <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-danger ring-2 ring-card" aria-hidden />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-80">
            <DropdownMenuLabel className="flex items-center justify-between">
              <span>Notifications</span>
              <Badge variant="secondary" className="text-[10px]">2 new</Badge>
            </DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={() => navigate('/follow-ups')} className="items-start gap-2.5 py-2.5">
              <div className="mt-0.5 rounded-md bg-amber-500/10 p-1.5 text-amber-700">
                <MessageSquareDiff className="h-3.5 w-3.5" aria-hidden />
              </div>
              <div className="text-xs leading-snug">
                <p className="font-medium text-foreground">3 follow-ups awaiting owner approval</p>
                <p className="mt-0.5 text-muted-foreground">Review in Follow-up Assistant</p>
              </div>
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => navigate('/compliance')} className="items-start gap-2.5 py-2.5">
              <div className="mt-0.5 rounded-md bg-danger/10 p-1.5 text-danger">
                <ShieldAlert className="h-3.5 w-3.5" aria-hidden />
              </div>
              <div className="text-xs leading-snug">
                <p className="font-medium text-foreground">Consent pre-flight blocked 2 sends</p>
                <p className="mt-0.5 text-muted-foreground">Inspect details in Consent Centre</p>
              </div>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button
              type="button"
              className="rounded-full ring-2 ring-transparent transition hover:ring-primary/25 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
              aria-label="Profile menu"
            >
              <Avatar className="h-8 w-8">
                <AvatarFallback className="bg-primary text-xs font-semibold text-primary-foreground">
                  {initials(demoBusiness.ownerName)}
                </AvatarFallback>
              </Avatar>
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56">
            <DropdownMenuLabel>
              <div className="flex flex-col">
                <span className="font-semibold">{demoBusiness.ownerName}</span>
                <span className="text-xs font-normal text-muted-foreground">{demoBusiness.name}</span>
              </div>
            </DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={() => navigate('/brand')}>
              <User className="mr-2 h-4 w-4 text-muted-foreground" aria-hidden /> Brand Profile
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => navigate('/settings')}>
              <Settings2 className="mr-2 h-4 w-4 text-muted-foreground" aria-hidden /> Settings
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
