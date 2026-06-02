import type { ReactNode } from "react";

type SectionCardProps = {
  id?: string;
  title?: string;
  eyebrow?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
};

export function SectionCard({ id, title, eyebrow, action, children, className = "" }: SectionCardProps) {
  return (
    <section
      id={id}
      className={`animate-command-fade rounded-lg border border-line/80 bg-panel/82 p-5 shadow-command backdrop-blur transition-[border-color,box-shadow,transform] duration-200 hover:border-line ${className}`}
    >
      {(title || eyebrow || action) ? (
        <div className="mb-5 flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            {eyebrow ? (
              <p className="mb-2 font-mono text-[11px] font-semibold uppercase tracking-[0.16em] text-signal">
                {eyebrow}
              </p>
            ) : null}
            {title ? <h2 className="text-lg font-semibold text-frost">{title}</h2> : null}
          </div>
          {action ? <div className="shrink-0">{action}</div> : null}
        </div>
      ) : null}
      {children}
    </section>
  );
}
