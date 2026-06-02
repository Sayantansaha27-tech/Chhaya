type StatusBadgeTone = "available" | "blocked" | "warning" | "neutral" | "offline" | "review";

const toneClasses: Record<StatusBadgeTone, string> = {
  available: "border-signal/60 bg-signal/10 text-signal",
  blocked: "border-amber/70 bg-amber/10 text-amber",
  warning: "border-violet/70 bg-violet/10 text-violet",
  neutral: "border-line bg-white/5 text-steel",
  offline: "border-white/25 bg-white/5 text-frost",
  review: "border-frost/40 bg-frost/8 text-frost"
};

const toneDots: Record<StatusBadgeTone, string> = {
  available: "bg-signal",
  blocked: "bg-amber",
  warning: "bg-violet",
  neutral: "bg-steel",
  offline: "bg-white/55",
  review: "bg-frost"
};

type StatusBadgeProps = {
  label: string;
  tone?: StatusBadgeTone;
  className?: string;
};

export function StatusBadge({ label, tone = "neutral", className = "" }: StatusBadgeProps) {
  return (
    <span
      className={`inline-flex items-center gap-2 rounded-md border px-2.5 py-1 font-mono text-[11px] font-semibold uppercase ${toneClasses[tone]} ${className}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${toneDots[tone]}`} aria-hidden="true" />
      {label}
    </span>
  );
}
