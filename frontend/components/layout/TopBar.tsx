import Link from "next/link";
import { ArrowRight, Bot, Database, PlugZap } from "lucide-react";
import { StatusBadge } from "../common/StatusBadge";
import { commandCenterNavItems } from "./Sidebar";

type TopBarProps = {
  coreAvailable: boolean;
  integrationAvailable: boolean;
};

export function TopBar({ coreAvailable, integrationAvailable }: TopBarProps) {
  return (
    <header className="sticky top-0 z-30 border-b border-line bg-ink/88 px-4 py-3 backdrop-blur md:px-6">
      <div className="flex flex-col gap-3 xl:flex-row xl:items-center xl:justify-between">
        <div>
          <p className="font-mono text-[11px] font-semibold uppercase tracking-[0.18em] text-signal">
            Agent Governance Command Center
          </p>
          <h1 className="mt-1 text-xl font-semibold text-frost md:text-2xl">
            Govern every AI-agent action before it becomes a business incident.
          </h1>
        </div>
        <div className="flex flex-wrap gap-2">
          <StatusBadge
            label={coreAvailable ? "Core runtime active" : "Core runtime offline"}
            tone={coreAvailable ? "available" : "offline"}
          />
          <StatusBadge
            label={integrationAvailable ? "Integration SDK available" : "Integration SDK offline"}
            tone={integrationAvailable ? "available" : "offline"}
          />
          <span className="inline-flex items-center gap-2 rounded-md border border-line bg-white/5 px-2.5 py-1 font-mono text-[11px] font-semibold uppercase text-steel">
            <Database className="h-3.5 w-3.5" aria-hidden="true" />
            MongoDB Atlas + Gemini live
          </span>
          <Link
            href="/procurementops/agent"
            className="inline-flex items-center gap-2 rounded-md border border-signal/50 bg-signal/12 px-2.5 py-1 font-mono text-[11px] font-semibold uppercase text-frost transition hover:bg-signal/20"
          >
            <Bot className="h-3.5 w-3.5" aria-hidden="true" />
            Agent Console
            <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
          </Link>
          <Link
            href="/procurementops"
            className="inline-flex items-center gap-2 rounded-md border border-line bg-white/5 px-2.5 py-1 font-mono text-[11px] font-semibold uppercase text-steel transition hover:text-frost"
          >
            <PlugZap className="h-3.5 w-3.5" aria-hidden="true" />
            Governance Console
            <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
          </Link>
          <Link
            href="/procurementops/ops"
            className="inline-flex items-center gap-2 rounded-md border border-line bg-white/5 px-2.5 py-1 font-mono text-[11px] font-semibold uppercase text-steel transition hover:text-frost"
          >
            Operations Console
            <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
          </Link>
        </div>
      </div>
      <nav aria-label="Mobile command center navigation" className="mt-3 flex gap-2 overflow-x-auto pb-1 scrollbar-thin lg:hidden">
        {commandCenterNavItems.map((item) => (
          <a
            key={`${item.label}-${item.href}-mobile`}
            href={item.href}
            className="shrink-0 rounded-md border border-line bg-white/5 px-3 py-2 text-xs font-semibold uppercase text-steel transition hover:bg-white/10 hover:text-frost"
          >
            {item.label}
          </a>
        ))}
      </nav>
    </header>
  );
}
