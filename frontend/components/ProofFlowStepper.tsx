import { CheckCircle2 } from "lucide-react";
import type { DemoStepResult } from "../lib/types";
import { formatSnakeCaseLabel } from "../lib/formatters";

export function ProofFlowStepper({ steps }: { steps: DemoStepResult[] }) {
  return (
    <section className="rounded-lg border border-line bg-panel/80 p-5">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase text-signal">Proof Flow</p>
          <h2 className="mt-2 text-xl font-semibold text-frost">Failure to replay verification</h2>
        </div>
        <span className="font-mono text-xs uppercase text-steel">{steps.length} stages</span>
      </div>

      <div className="mt-6 grid gap-3 lg:grid-cols-6">
        {steps.map((step, index) => (
          <article key={step.step_id} className="relative rounded-lg border border-line bg-ink/45 p-4">
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs text-steel">{String(index + 1).padStart(2, "0")}</span>
              <CheckCircle2 aria-hidden="true" className="h-4 w-4 text-signal" />
            </div>
            <h3 className="mt-4 text-sm font-semibold text-frost">{step.step_name}</h3>
            <p className="mt-2 text-xs leading-5 text-steel">{step.summary}</p>
            <p className="mt-4 font-mono text-xs uppercase text-signal">
              {step.artifact_id ?? formatSnakeCaseLabel(step.artifact_type)}
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}
