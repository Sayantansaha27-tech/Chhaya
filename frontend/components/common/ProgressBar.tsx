type ProgressBarProps = {
  label: string;
  value: number;
  max?: number;
  helper?: string;
};

export function ProgressBar({ label, value, max = 100, helper }: ProgressBarProps) {
  const percentage = max <= 0 ? 0 : Math.max(0, Math.min(100, Math.round((value / max) * 100)));

  return (
    <div>
      <div className="mb-2 flex items-center justify-between gap-3 text-sm">
        <span className="font-medium text-frost">{label}</span>
        <span className="font-mono text-xs text-steel">{helper ?? `${percentage}%`}</span>
      </div>
      <div
        className="h-2 overflow-hidden rounded-full border border-line bg-ink"
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={max}
        aria-valuenow={Math.round((percentage / 100) * max)}
      >
        <div className="h-full rounded-full bg-signal/80 transition-all duration-700" style={{ width: `${percentage}%` }} />
      </div>
    </div>
  );
}
