import { Route, Routes } from 'react-router-dom';
import { AppLayout } from '@/components/layout/AppLayout';
import Dashboard from '@/pages/Dashboard';
import Leads from '@/pages/Leads';
import LeadDetail from '@/pages/LeadDetail';
import Intelligence from '@/pages/Intelligence';
import FollowUps from '@/pages/FollowUps';
import ContentStudio from '@/pages/ContentStudio';
import Planner from '@/pages/Planner';
import Campaigns from '@/pages/Campaigns';
import CampaignDetail from '@/pages/CampaignDetail';
import Analytics from '@/pages/Analytics';
import Catalogue from '@/pages/Catalogue';
import BrandProfile from '@/pages/BrandProfile';
import Compliance from '@/pages/Compliance';
import Copilot from '@/pages/Copilot';
import Settings from '@/pages/Settings';
import Landing from '@/pages/Landing';
import NotFound from '@/pages/NotFound';

function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route element={<AppLayout />}>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/leads" element={<Leads />} />
        <Route path="/leads/:leadId" element={<LeadDetail />} />
        <Route path="/intelligence" element={<Intelligence />} />
        <Route path="/follow-ups" element={<FollowUps />} />
        <Route path="/content" element={<ContentStudio />} />
        <Route path="/planner" element={<Planner />} />
        <Route path="/campaigns" element={<Campaigns />} />
        <Route path="/campaigns/:campaignId" element={<CampaignDetail />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/catalogue" element={<Catalogue />} />
        <Route path="/brand" element={<BrandProfile />} />
        <Route path="/compliance" element={<Compliance />} />
        <Route path="/copilot" element={<Copilot />} />
        <Route path="/settings" element={<Settings />} />
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}

export default App;
