import { Loader2 } from "lucide-react";

export function LoadingState({ label = "Loading Agent BlackBox..." }: { label?: string }) {
  return (
    <div className="flex items-center gap-3 rounded-lg border border-line bg-panel/80 px-4 py-3 text-sm text-steel">
      <Loader2 aria-hidden="true" className="h-4 w-4 animate-spin text-signal" />
      <span>{label}</span>
    </div>
  );
}
