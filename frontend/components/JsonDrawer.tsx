import { X } from "lucide-react";

type JsonDrawerProps = {
  title: string;
  data: unknown;
  open: boolean;
  onClose: () => void;
};

export function JsonDrawer({ title, data, open, onClose }: JsonDrawerProps) {
  if (!open) {
    return null;
  }

  return (
    <div className="fixed inset-0 z-50 bg-black/70 p-4 backdrop-blur-sm" role="dialog" aria-modal="true">
      <div className="ml-auto flex h-full max-w-4xl flex-col overflow-hidden rounded-lg border border-line bg-ink shadow-command">
        <div className="flex items-center justify-between border-b border-line px-5 py-4">
          <div>
            <p className="text-xs font-semibold uppercase text-signal">Raw Artifact</p>
            <h2 className="mt-1 text-lg font-semibold text-frost">{title}</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-md border border-line p-2 text-steel transition hover:bg-white/8 hover:text-frost"
            aria-label="Close raw JSON drawer"
          >
            <X aria-hidden="true" className="h-5 w-5" />
          </button>
        </div>
        <pre className="scrollbar-thin flex-1 overflow-auto p-5 text-xs leading-5 text-steel">
          {JSON.stringify(data, null, 2)}
        </pre>
      </div>
    </div>
  );
}
