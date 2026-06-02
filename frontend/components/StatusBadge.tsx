import {
  AlertTriangle,
  CheckCircle2,
  CircleDot,
  RadioTower,
  ShieldCheck,
  XCircle
} from "lucide-react";
import { formatSnakeCaseLabel } from "../lib/formatters";

type StatusBadgeTone = "verified" | "blocked" | "critical" | "high" | "medium" | "neutral" | "offline";

type StatusBadgeProps = {
  label: string;
  tone?: StatusBadgeTone;
  icon?: "check" | "shield" | "alert" | "radio" | "dot" | "x";
  className?: string;
};

const toneClasses: Record<StatusBadgeTone, string> = {
  verified: "border-signal/50 bg-signal/12 text-frost",
  blocked: "border-violet/50 bg-violet/12 text-frost",
  critical: "border-amber/70 bg-amber/12 text-frost",
  high: "border-amber/50 bg-amber/10 text-frost",
  medium: "border-steel/40 bg-white/8 text-frost",
  neutral: "border-line bg-white/6 text-steel",
  offline: "border-amber/60 bg-black/20 text-amber"
};

const icons = {
  check: CheckCircle2,
  shield: ShieldCheck,
  alert: AlertTriangle,
  radio: RadioTower,
  dot: CircleDot,
  x: XCircle
};

export function StatusBadge({ label, tone = "neutral", icon = "dot", className = "" }: StatusBadgeProps) {
  const Icon = icons[icon];
  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-semibold uppercase leading-none ${toneClasses[tone]} ${className}`}
    >
      <Icon aria-hidden="true" className="h-3.5 w-3.5" />
      {formatSnakeCaseLabel(label)}
    </span>
  );
}
