import { Skeleton } from '@/components/ui/skeleton';
import { AlertCircle, ArrowDownRight, ArrowRight, ArrowUpRight, RefreshCw } from 'lucide-react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';
import type { ReactNode } from 'react';

export function PageHeader({
  title,
  description,
  actions,
  badge,
}: {
  title: string;
  description?: string;
  actions?: ReactNode;
  badge?: ReactNode;
}) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div className="min-w-0 space-y-1">
        <div className="flex flex-wrap items-center gap-2.5">
          <h1 className="text-2xl font-semibold tracking-[-0.02em] text-foreground">{title}</h1>
          {badge}
        </div>
        {description && (
          <p className="max-w-3xl text-sm leading-relaxed text-muted-foreground">{description}</p>
        )}
      </div>
      {actions && <div className="flex shrink-0 flex-wrap items-center gap-2">{actions}</div>}
    </div>
  );
}

export function StatCard({
  label,
  value,
  trend,
  trendPositive,
  hint,
  loading,
  icon,
  tone = 'default',
}: {
  label: string;
  value: string;
  trend?: string;
  trendPositive?: boolean;
  hint?: string;
  loading?: boolean;
  icon?: ReactNode;
  tone?: 'default' | 'primary' | 'success' | 'warning' | 'danger';
}) {
  const toneRing: Record<NonNullable<typeof tone>, string> = {
    default: 'bg-muted/70 text-muted-foreground',
    primary: 'bg-primary/10 text-primary',
    success: 'bg-success/10 text-success',
    warning: 'bg-amber-500/10 text-amber-700',
    danger: 'bg-danger/10 text-danger',
  };

  return (
    <div className="card-surface p-4 hover:shadow-card-hover">
      <div className="flex items-start justify-between gap-2">
        <p className="text-xs font-medium text-muted-foreground">{label}</p>
        {icon && (
          <div className={cn('flex h-7 w-7 shrink-0 items-center justify-center rounded-lg', toneRing[tone])}>
            {icon}
          </div>
        )}
      </div>
      {loading ? (
        <Skeleton className="mt-2.5 h-8 w-20" />
      ) : (
        <p className="mt-1.5 text-2xl font-semibold tracking-tight tabular-nums text-foreground">
          {value}
        </p>
      )}
      {trend && !loading && (
        <p className={cn('mt-1.5 flex items-center gap-1 text-xs font-medium', trendPositive ? 'text-success' : 'text-danger')}>
          {trendPositive ? <ArrowUpRight className="h-3.5 w-3.5" aria-hidden /> : <ArrowDownRight className="h-3.5 w-3.5" aria-hidden />}
          <span>{trend}</span>
          {hint && <span className="ml-0.5 font-normal text-muted-foreground">· {hint}</span>}
        </p>
      )}
      {!trend && hint && <p className="mt-1.5 text-xs text-muted-foreground">{hint}</p>}
    </div>
  );
}

export function SectionCard({
  title,
  description,
  actions,
  children,
  className,
  noPadding = false,
}: {
  title: string;
  description?: string;
  actions?: ReactNode;
  children: ReactNode;
  className?: string;
  noPadding?: boolean;
}) {
  return (
    <section className={cn('card-surface overflow-hidden', className)}>
      <div className="flex flex-col gap-2.5 border-b border-border/75 bg-card px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="min-w-0">
          <h2 className="section-title">{title}</h2>
          {description && <p className="mt-0.5 text-xs text-muted-foreground leading-relaxed">{description}</p>}
        </div>
        {actions && <div className="flex shrink-0 flex-wrap items-center gap-2">{actions}</div>}
      </div>
      <div className={noPadding ? '' : 'p-5'}>{children}</div>
    </section>
  );
}

export function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon?: ReactNode;
  title: string;
  description?: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center px-6 py-12 text-center">
      {icon && (
        <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-full border border-border/80 bg-muted/60 text-muted-foreground">
          {icon}
        </div>
      )}
      <p className="text-sm font-medium text-foreground">{title}</p>
      {description && <p className="mt-1 max-w-sm text-xs text-muted-foreground leading-relaxed">{description}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function ActionLink({ to, label }: { to: string; label: string }) {
  return (
    <Link to={to} className="inline-flex items-center gap-1 text-sm font-medium text-primary hover:underline">
      {label} <ArrowRight className="h-3.5 w-3.5" aria-hidden />
    </Link>
  );
}

export function ApiErrorAlert({
  error,
  onRetry,
}: {
  error: unknown;
  onRetry?: () => void;
}) {
  const msg = error instanceof Error ? error.message : 'Unable to reach the GrowthMitra backend.';
  return (
    <div
      role="alert"
      className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-danger/30 bg-danger/10 p-4 text-sm text-foreground"
    >
      <div className="flex items-start gap-3">
        <div className="mt-0.5 rounded-full bg-danger/15 p-1.5 text-danger">
          <AlertCircle className="h-4 w-4 shrink-0" aria-hidden />
        </div>
        <div>
          <p className="font-medium text-foreground">Backend request failed</p>
          <p className="mt-0.5 text-xs text-muted-foreground">{msg}</p>
        </div>
      </div>
      {onRetry && (
        <Button size="sm" variant="outline" onClick={onRetry}>
          <RefreshCw className="h-3.5 w-3.5" /> Retry
        </Button>
      )}
    </div>
  );
}
