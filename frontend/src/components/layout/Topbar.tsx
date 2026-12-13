import { Bell, Languages, Search, Settings2, User } from 'lucide-react';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel,
  DropdownMenuSeparator, DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Badge } from '@/components/ui/badge';
import { UI_LANGUAGES, useApp } from '@/context/AppContext';
import { DATA_MODE } from '@/services/apiClient';
import { demoBusiness } from '@/data/demoData';
import { initials } from '@/lib/format';

export function Topbar() {
  const { lang, setLang } = useApp();
  const navigate = useNavigate();
  const [query, setQuery] = useState('');
  const isDemo = DATA_MODE === 'demo';

  const handleSearchKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      const q = query.trim();
      navigate(q ? `/leads?q=${encodeURIComponent(q)}` : '/leads');
    }
  };

  return (
    <header className="sticky top-0 z-30 flex h-14 items-center gap-3 border-b border-border bg-card/95 px-4 backdrop-blur supports-[backdrop-filter]:bg-card/80">
      <div className="hidden min-w-0 flex-1 items-center gap-2 sm:flex">
        <Search className="h-4 w-4 shrink-0 text-muted-foreground" aria-hidden />
        <Input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleSearchKeyDown}
          placeholder="Search leads and press Enter…"
          className="h-9 max-w-md border-none bg-muted/60 focus-visible:ring-1"
          aria-label="Search leads"
        />
      </div>
      <div className="flex flex-1 items-center justify-end gap-2 sm:flex-none sm:ml-auto">
        <Badge variant={isDemo ? 'warning' : 'success'} className="hidden gap-1 whitespace-nowrap sm:inline-flex">
          {isDemo ? 'Demo Mode — sample data' : 'Live API'}
        </Badge>
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="sm" className="gap-1.5" aria-label="Select interface language">
              <Languages className="h-4 w-4" aria-hidden />
              <span className="hidden text-xs sm:inline">{UI_LANGUAGES.find((l) => l.value === lang)?.native}</span>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuLabel>Interface language</DropdownMenuLabel>
            <DropdownMenuSeparator />
            {UI_LANGUAGES.map((l) => (
              <DropdownMenuItem key={l.value} onClick={() => setLang(l.value)} className={l.value === lang ? 'bg-accent' : ''}>
                {l.native} <span className="ml-auto text-xs text-muted-foreground">{l.label}</span>
              </DropdownMenuItem>
            ))}
          </DropdownMenuContent>
        </DropdownMenu>

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon" aria-label="Notifications" className="relative">
              <Bell className="h-4 w-4" aria-hidden />
              <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-danger" aria-hidden />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-72">
            <DropdownMenuLabel>Notifications (Demo)</DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={() => navigate('/follow-ups')}>
              <div className="text-xs">
                <p className="font-medium">3 follow-ups awaiting owner approval</p>
                <p className="text-muted-foreground">Review in Follow-up Assistant</p>
              </div>
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => navigate('/compliance')}>
              <div className="text-xs">
                <p className="font-medium">Consent pre-flight blocked 2 sends</p>
                <p className="text-muted-foreground">Inspect details in Consent Centre</p>
              </div>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button className="rounded-full focus-visible:outline focus-visible:outline-2 focus-visible:outline-ring" aria-label="Profile menu">
              <Avatar className="h-8 w-8">
                <AvatarFallback className="bg-primary text-primary-foreground text-xs">{initials(demoBusiness.ownerName)}</AvatarFallback>
              </Avatar>
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuLabel>
              <div className="flex flex-col">
                <span>{demoBusiness.ownerName}</span>
                <span className="text-xs font-normal text-muted-foreground">{demoBusiness.name}</span>
              </div>
            </DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={() => navigate('/brand')}>
              <User className="mr-2 h-4 w-4" aria-hidden /> Brand Profile
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => navigate('/settings')}>
              <Settings2 className="mr-2 h-4 w-4" aria-hidden /> Settings
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
