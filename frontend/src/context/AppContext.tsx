import { createContext, useContext, useState, type ReactNode } from 'react';
import { UI_LANGUAGES, translate, type UiLanguage } from '@/lib/i18n';

interface AppCtx {
  lang: UiLanguage;
  setLang: (l: UiLanguage) => void;
  t: (key: string) => string;
}

const AppContext = createContext<AppCtx | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [lang, setLang] = useState<UiLanguage>('en');
  const t = (key: string) => translate(lang, key);
  return <AppContext.Provider value={{ lang, setLang, t }}>{children}</AppContext.Provider>;
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used within AppProvider');
  return ctx;
}

export { UI_LANGUAGES };
