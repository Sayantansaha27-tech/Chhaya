import {
  Activity,
  Boxes,
  Braces,
  Gauge,
  KeyRound,
  Network,
  ShieldCheck,
  Siren,
  SlidersHorizontal,
  TerminalSquare
} from "lucide-react";

export const commandCenterNavItems = [
  { label: "Overview", href: "#overview", icon: Gauge },
  { label: "Agents", href: "#registries", icon: Network },
  { label: "Tools", href: "#registries", icon: TerminalSquare },
  { label: "Policies", href: "#governance", icon: KeyRound },
  { label: "Action Attempts", href: "#attempts", icon: Activity },
  { label: "Decisions", href: "#decisions", icon: SlidersHorizontal },
  { label: "Risks", href: "#risks", icon: Siren },
  { label: "Controls", href: "#controls", icon: ShieldCheck },
  { label: "Integrations", href: "#integrations", icon: Boxes },
  { label: "Audit Package", href: "#audit", icon: Braces }
];

export function Sidebar() {
  return (
    <aside className="hidden min-h-screen w-72 shrink-0 border-r border-line bg-ink/92 px-4 py-5 lg:sticky lg:top-0 lg:block">
      <div className="mb-8 flex items-center gap-3 px-2">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-signal/40 bg-signal/10">
          <ShieldCheck className="h-5 w-5 text-signal" aria-hidden="true" />
        </div>
        <div>
          <p className="text-sm font-semibold text-frost">Agent BlackBox</p>
          <p className="text-xs text-steel">Governance Command Center</p>
        </div>
      </div>

      <nav aria-label="Main navigation" className="space-y-1">
        {commandCenterNavItems.map((item) => {
          const Icon = item.icon;
          return (
            <a
              key={`${item.label}-${item.href}`}
              href={item.href}
              className="group flex items-center gap-3 rounded-md px-3 py-2.5 text-sm font-medium text-steel transition hover:bg-white/8 hover:text-frost"
            >
              <Icon className="h-4 w-4 text-steel transition group-hover:text-signal" aria-hidden="true" />
              {item.label}
            </a>
          );
        })}
      </nav>
    </aside>
  );
}
