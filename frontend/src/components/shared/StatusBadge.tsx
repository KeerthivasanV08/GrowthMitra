import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import { CheckCircle2, XCircle, AlertTriangle, Clock, Ban, HelpCircle } from 'lucide-react';

type Variant = 'success' | 'warning' | 'danger' | 'info' | 'neutral' | 'primary';

const styles: Record<Variant, string> = {
  success: 'bg-success/10 text-success border-success/25',
  warning: 'bg-amber-500/10 text-amber-800 border-amber-600/25',
  danger: 'bg-danger/10 text-danger border-danger/25',
  info: 'bg-info/10 text-info border-info/25',
  neutral: 'bg-muted text-muted-foreground border-border',
  primary: 'bg-primary/10 text-primary border-primary/25',
};

const icons: Record<Variant, typeof CheckCircle2> = {
  success: CheckCircle2,
  warning: AlertTriangle,
  danger: XCircle,
  info: Clock,
  neutral: HelpCircle,
  primary: CheckCircle2,
};

export function StatusBadge({
  variant,
  label,
  className,
  withIcon = true,
}: {
  variant: Variant;
  label: string;
  className?: string;
  withIcon?: boolean;
}) {
  const Icon = icons[variant];
  return (
    <Badge
      variant="outline"
      className={cn('gap-1 whitespace-nowrap font-medium capitalize', styles[variant], className)}
    >
      {withIcon && <Icon className="h-3 w-3 shrink-0" aria-hidden />}
      {label}
    </Badge>
  );
}

export function consentVariant(status: string): Variant {
  switch (status) {
    case 'granted':
      return 'success';
    case 'missing':
      return 'warning';
    case 'withdrawn':
    case 'blocked':
      return 'danger';
    case 'expired':
      return 'info';
    default:
      return 'neutral';
  }
}

export function temperatureVariant(t: string): Variant {
  switch (t) {
    case 'hot':
      return 'danger';
    case 'warm':
      return 'warning';
    case 'cold':
      return 'info';
    default:
      return 'neutral';
  }
}

export function statusVariant(s: string): Variant {
  switch (s) {
    case 'won':
    case 'qualified':
    case 'published':
    case 'active':
    case 'approved':
      return 'success';
    case 'new':
    case 'draft':
      return 'primary';
    case 'contacted':
      return 'info';
    case 'lost':
      return 'danger';
    default:
      return 'neutral';
  }
}

export function ScoreBar({ value, className }: { value: number; className?: string }) {
  const clamped = Math.min(100, Math.max(0, value));
  const color = clamped >= 75 ? 'bg-success' : clamped >= 50 ? 'bg-amber-500' : 'bg-danger';
  return (
    <div className={cn('h-1.5 w-full overflow-hidden rounded-full bg-muted', className)} role="presentation">
      <div
        className={cn('h-full rounded-full transition-all duration-500 ease-out', color)}
        style={{ width: `${clamped}%` }}
      />
    </div>
  );
}

export { Ban };
