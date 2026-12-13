export type UiLanguage = 'en' | 'ta' | 'hi';

export const UI_LANGUAGES: { value: UiLanguage; label: string; native: string }[] = [
  { value: 'en', label: 'English', native: 'English' },
  { value: 'ta', label: 'Tamil', native: 'தமிழ்' },
  { value: 'hi', label: 'Hindi', native: 'हिन्दी' },
];

// Basic dictionary for main navigation and common labels.
// Missing keys fall back to English rather than showing broken mixed strings.
type Dict = Record<string, string>;

const en: Dict = {
  'nav.overview': 'Overview',
  'nav.today': 'Today',
  'nav.growth': 'Growth Workspace',
  'nav.leads': 'Leads',
  'nav.intelligence': 'Lead Intelligence',
  'nav.followups': 'Follow-up Assistant',
  'nav.content': 'Content Studio',
  'nav.planner': 'Social Planner',
  'nav.campaigns': 'Campaigns',
  'nav.analytics': 'Analytics',
  'nav.business': 'Business',
  'nav.catalogue': 'Product Catalogue',
  'nav.brand': 'Brand Profile',
  'nav.compliance': 'Consent & Compliance',
  'nav.assistant': 'Assistant',
  'nav.copilot': 'Growth Copilot',
  'nav.system': 'System',
  'nav.settings': 'Settings',
  'common.save': 'Save',
  'common.cancel': 'Cancel',
  'common.search': 'Search',
  'common.add': 'Add',
  'common.demo': 'Demo Mode',
};

const ta: Dict = {
  'nav.overview': 'மேலோட்டம்',
  'nav.today': 'இன்று',
  'nav.growth': 'வளர்ச்சி பணியிடம்',
  'nav.leads': 'வாடிக்கையாளர் விவரங்கள்',
  'nav.intelligence': 'விவரப் பகுப்பாய்வு',
  'nav.followups': 'பின்தொடர் உதவியாளர்',
  'nav.content': 'உள்ளடக்க ஸ்டூடியோ',
  'nav.planner': 'சமூக ஊடக திட்டமிடல்',
  'nav.campaigns': 'பிரச்சாரங்கள்',
  'nav.analytics': 'பகுப்பாய்வு',
  'nav.business': 'வணிகம்',
  'nav.catalogue': 'பொருள் பட்டியல்',
  'nav.brand': 'வணிகச் சுயவிவரம்',
  'nav.compliance': 'அனுமதி மற்றும் இணக்கம்',
  'nav.assistant': 'உதவியாளர்',
  'nav.copilot': 'வளர்ச்சி உதவியாளர்',
  'nav.system': 'அமைப்பு',
  'nav.settings': 'அமைப்புகள்',
  'common.save': 'சேமி',
  'common.cancel': 'ரத்து',
  'common.search': 'தேடு',
  'common.add': 'சேர்',
  'common.demo': 'சோதனை முறை',
};

const hi: Dict = {
  'nav.overview': 'अवलोकन',
  'nav.today': 'आज',
  'nav.growth': 'ग्रोथ वर्कस्पेस',
  'nav.leads': 'लीड्स',
  'nav.intelligence': 'लीड इंटेलिजेंस',
  'nav.followups': 'फॉलो-अप सहायक',
  'nav.content': 'कंटेंट स्टूडियो',
  'nav.planner': 'सोशल प्लानर',
  'nav.campaigns': 'कैंपेन',
  'nav.analytics': 'एनालिटिक्स',
  'nav.business': 'व्यवसाय',
  'nav.catalogue': 'उत्पाद सूची',
  'nav.brand': 'ब्रांड प्रोफ़ाइल',
  'nav.compliance': 'सहमति और अनुपालन',
  'nav.assistant': 'सहायक',
  'nav.copilot': 'ग्रोथ कोपायलट',
  'nav.system': 'सिस्टम',
  'nav.settings': 'सेटिंग्स',
  'common.save': 'सहेजें',
  'common.cancel': 'रद्द करें',
  'common.search': 'खोजें',
  'common.add': 'जोड़ें',
  'common.demo': 'डेमो मोड',
};

const dictionaries: Record<UiLanguage, Dict> = { en, ta, hi };

export const translate = (lang: UiLanguage, key: string): string =>
  dictionaries[lang]?.[key] ?? dictionaries.en[key] ?? key;
