import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from 'react';
import { UI_LANGUAGES, translate, translateUiText, type UiLanguage } from '@/lib/i18n';

interface AppCtx {
  lang: UiLanguage;
  setLang: (l: UiLanguage) => void;
  t: (key: string) => string;
}

const AppContext = createContext<AppCtx | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [lang, updateLang] = useState<UiLanguage>(() => {
    const saved = typeof window !== 'undefined' ? window.localStorage.getItem('gm-language') : null;
    return saved === 'ta' || saved === 'hi' ? saved : 'en';
  });
  const setLang = (next: UiLanguage) => {
    window.localStorage.setItem('gm-language', next);
    updateLang(next);
  };
  const t = (key: string) => translate(lang, key);
  return (
    <AppContext.Provider value={{ lang, setLang, t }}>
      {children}
      <LocaleTextLayer lang={lang} />
    </AppContext.Provider>
  );
}

function LocaleTextLayer({ lang }: { lang: UiLanguage }) {
  const textRecords = useRef(new WeakMap<Text, { source: string; rendered: string }>());
  const attributeRecords = useRef(new WeakMap<Element, Map<string, { source: string; rendered: string }>>());

  useEffect(() => {
    document.documentElement.lang = lang;

    const localizeText = (node: Text) => {
      const current = node.data;
      const record = textRecords.current.get(node);
      const source = record && current === record.rendered ? record.source : current;
      const trimmed = source.trim();
      if (!trimmed) return;
      const localized = translateUiText(lang, trimmed);
      const leading = source.slice(0, source.indexOf(trimmed));
      const trailing = source.slice(source.indexOf(trimmed) + trimmed.length);
      const rendered = `${leading}${localized}${trailing}`;
      textRecords.current.set(node, { source, rendered });
      if (current !== rendered) node.data = rendered;
    };

    const localizeAttribute = (element: Element, attribute: string) => {
      const current = element.getAttribute(attribute);
      if (current === null) return;
      let records = attributeRecords.current.get(element);
      if (!records) {
        records = new Map();
        attributeRecords.current.set(element, records);
      }
      const record = records.get(attribute);
      const source = record && current === record.rendered ? record.source : current;
      const rendered = translateUiText(lang, source);
      records.set(attribute, { source, rendered });
      if (current !== rendered) element.setAttribute(attribute, rendered);
    };

    const visit = (node: Node) => {
      if (node.nodeType === Node.TEXT_NODE) {
        const parent = node.parentElement;
        if (parent && !parent.closest('script, style, textarea, input, [contenteditable="true"]')) {
          localizeText(node as Text);
        }
        return;
      }
      if (node instanceof Element) {
        ['aria-label', 'placeholder', 'title'].forEach((attribute) => localizeAttribute(node, attribute));
      }
      node.childNodes.forEach(visit);
    };

    visit(document.body);
    const observer = new MutationObserver((mutations) => {
      mutations.forEach((mutation) => {
        if (mutation.type === 'characterData') visit(mutation.target);
        else if (mutation.type === 'attributes') visit(mutation.target);
        else mutation.addedNodes.forEach(visit);
      });
    });
    observer.observe(document.body, {
      subtree: true,
      childList: true,
      characterData: true,
      attributes: true,
      attributeFilter: ['aria-label', 'placeholder', 'title'],
    });

    return () => observer.disconnect();
  }, [lang]);

  return null;
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used within AppProvider');
  return ctx;
}

export { UI_LANGUAGES };
