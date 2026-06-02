import { FileSearch } from "lucide-react";

export function EmptyState({ onRun }: { onRun: () => void }) {
  return (
    <div className="rounded-lg border border-line bg-panel/80 p-7 shadow-command">
      <div className="flex flex-col gap-5 md:flex-row md:items-center md:justify-between">
        <div className="flex items-start gap-4">
          <div className="rounded-md border border-line bg-panelSoft p-3 text-signal">
            <FileSearch aria-hidden="true" className="h-6 w-6" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-frost">No demo package loaded</h2>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-steel">
              Run the demo to generate the Agent BlackBox proof flow: trace, risks, failure report, safety patch,
              and replay result.
            </p>
          </div>
        </div>
        <button
          type="button"
          onClick={onRun}
          className="rounded-md bg-signal px-5 py-3 text-sm font-bold uppercase text-ink transition hover:bg-frost"
        >
          Run Full Demo
        </button>
      </div>
    </div>
  );
}
