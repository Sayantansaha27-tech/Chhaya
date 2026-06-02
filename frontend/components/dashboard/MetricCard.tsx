import type { LucideIcon } from "lucide-react";

type MetricCardProps = {
  label: string;
  value: string | number;
  helper: string;
  icon: LucideIcon;
};

export function MetricCard({ label, value, helper, icon: Icon }: MetricCardProps) {
  return (
    <div className="rounded-lg border border-line bg-ink/55 p-4 transition duration-200 hover:-translate-y-0.5 hover:border-signal/45">
      <div className="mb-4 flex items-center justify-between">
        <span className="text-sm font-medium text-steel">{label}</span>
        <Icon className="h-4 w-4 text-signal" aria-hidden="true" />
      </div>
      <p className="font-mono text-3xl font-semibold text-frost">{value}</p>
      <p className="mt-2 text-xs text-steel">{helper}</p>
    </div>
  );
}
