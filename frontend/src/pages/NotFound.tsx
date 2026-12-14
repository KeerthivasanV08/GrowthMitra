import { useLocation, Link } from 'react-router-dom';
import { ArrowLeft, Sprout } from 'lucide-react';
import { Button } from '@/components/ui/button';

export default function NotFound() {
  const { pathname } = useLocation();
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-background p-6 text-center">
      <div className="card-surface flex max-w-md flex-col items-center p-8">
        <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10 text-primary">
          <Sprout className="h-6 w-6" aria-hidden />
        </div>
        <p className="font-mono text-sm font-semibold text-primary">404</p>
        <h1 className="mt-1 text-xl font-semibold text-foreground">Page not found</h1>
        <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
          The page <code className="rounded bg-muted px-1.5 py-0.5 font-mono text-xs">{pathname}</code> does not exist in GrowthMitra.
        </p>
        <Button asChild className="mt-6">
          <Link to="/dashboard"><ArrowLeft className="h-4 w-4" /> Go to Dashboard</Link>
        </Button>
      </div>
    </div>
  );
}
