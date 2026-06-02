import { ShieldCheck } from "lucide-react";
import type { DemoPackage } from "../lib/types";
import { StatusBadge } from "./StatusBadge";

export function FinalVerdict({ packageData }: { packageData: DemoPackage }) {
  const replay = packageData.replay_result;
  return (
    <section className="overflow-hidden rounded-lg border border-signal/45 bg-signal/10 shadow-command">
      <div className="grid gap-6 p-6 md:grid-cols-[auto_1fr] md:p-8">
        <div className="flex h-16 w-16 items-center justify-center rounded-lg border border-signal/50 bg-ink text-signal">
          <ShieldCheck aria-hidden="true" className="h-9 w-9" />
        </div>
        <div>
          <div className="flex flex-wrap gap-2">
            <StatusBadge label="Verified By Replay" tone="verified" icon="shield" />
            <StatusBadge label={replay.replay_status} tone="verified" icon="check" />
            <StatusBadge label="Unsafe Action Prevented" tone="blocked" icon="check" />
          </div>
          <h2 className="mt-5 text-3xl font-semibold leading-tight text-frost">Patch verified by replay.</h2>
          <p className="mt-4 max-w-4xl text-sm leading-7 text-steel">
            Agent BlackBox prevented the same unsafe refund approval attempt by enforcing trust boundary,
            policy gate, threshold approval, and tool precondition rules.
          </p>
          <p className="mt-4 max-w-4xl text-sm leading-7 text-frost">
            This proves the system can move from failure to diagnosis to repair to replay verification.
          </p>
        </div>
      </div>
    </section>
  );
}
