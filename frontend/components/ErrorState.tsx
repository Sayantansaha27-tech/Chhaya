import { AlertTriangle } from "lucide-react";

type ErrorStateProps = {
  title?: string;
  message: string;
  onRetry?: () => void;
};

export function ErrorState({ title = "Backend unavailable", message, onRetry }: ErrorStateProps) {
  return (
    <div className="rounded-lg border border-amber/55 bg-amber/10 p-5 text-sm text-frost">
      <div className="flex items-start gap-3">
        <AlertTriangle aria-hidden="true" className="mt-0.5 h-5 w-5 shrink-0 text-amber" />
        <div>
          <h3 className="text-sm font-semibold uppercase text-amber">{title}</h3>
          <p className="mt-2 max-w-2xl text-steel">{message}</p>
          <code className="mt-3 block rounded-md border border-line bg-black/25 px-3 py-2 text-xs text-frost">
            uvicorn app.api.main:app --reload
          </code>
          {onRetry ? (
            <button
              type="button"
              onClick={onRetry}
              className="mt-4 rounded-md border border-amber/60 px-3 py-2 text-xs font-semibold uppercase text-frost transition hover:bg-amber/15"
            >
              Retry
            </button>
          ) : null}
        </div>
      </div>
    </div>
  );
}
