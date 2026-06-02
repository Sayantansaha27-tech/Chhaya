import type { ReactNode } from "react";
import { Sidebar } from "./Sidebar";
import { TopBar } from "./TopBar";

type CommandCenterAppShellProps = {
  coreAvailable: boolean;
  integrationAvailable: boolean;
  children: ReactNode;
};

export function CommandCenterAppShell({
  coreAvailable,
  integrationAvailable,
  children
}: CommandCenterAppShellProps) {
  return (
    <div className="min-h-screen bg-ink text-frost">
      <div className="flex">
        <Sidebar />
        <div className="min-w-0 flex-1">
          <TopBar coreAvailable={coreAvailable} integrationAvailable={integrationAvailable} />
          <main className="mx-auto max-w-[1500px] px-4 py-6 md:px-6 lg:px-8">{children}</main>
        </div>
      </div>
    </div>
  );
}
