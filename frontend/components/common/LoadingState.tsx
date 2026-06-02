export function LoadingState({ label = "Loading command center..." }: { label?: string }) {
  return (
    <div className="rounded-lg border border-line bg-panel/70 p-5">
      <div className="mb-4 h-3 w-48 rounded bg-white/10" />
      <div className="grid gap-3 md:grid-cols-3">
        <div className="h-24 rounded-lg bg-white/7" />
        <div className="h-24 rounded-lg bg-white/7" />
        <div className="h-24 rounded-lg bg-white/7" />
      </div>
      <p className="mt-4 text-sm text-steel">{label}</p>
    </div>
  );
}
