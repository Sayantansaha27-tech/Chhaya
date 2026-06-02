type JsonInspectorProps = {
  title?: string;
  data: unknown;
  defaultOpen?: boolean;
};

export function JsonInspector({ title = "Raw JSON", data, defaultOpen = false }: JsonInspectorProps) {
  return (
    <details className="rounded-lg border border-line bg-ink/70" open={defaultOpen}>
      <summary className="cursor-pointer px-4 py-3 text-sm font-semibold text-frost">{title}</summary>
      <pre className="max-h-[420px] overflow-auto border-t border-line p-4 font-mono text-xs leading-relaxed text-steel scrollbar-thin">
        {JSON.stringify(data ?? {}, null, 2)}
      </pre>
    </details>
  );
}
