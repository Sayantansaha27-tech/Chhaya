import { AlertTriangle } from "lucide-react";

export function ErrorState({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div className="rounded-lg border border-amber/50 bg-amber/10 p-5">
      <div className="flex items-start gap-3">
        <AlertTriangle className="mt-0.5 h-5 w-5 text-amber" aria-hidden="true" />
        <div className="min-w-0 flex-1">
          <h2 className="text-base font-semibold text-frost">Backend unavailable</h2>
          <p className="mt-2 text-sm text-steel">{message}</p>
          <p className="mt-3 rounded-md border border-line bg-ink px-3 py-2 font-mono text-xs text-frost">
            uvicorn app.api.main:app --reload
          </p>
        </div>
        <button
          type="button"
          onClick={onRetry}
          className="rounded-md border border-line px-3 py-2 text-sm font-semibold text-frost transition hover:bg-white/8"
        >
          Retry
        </button>
      </div>
    </div>
  );
}
