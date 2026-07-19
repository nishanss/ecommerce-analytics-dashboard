"use client";

import { clearToken } from "@/lib/auth";
import { useRouter } from "next/navigation";

const NAV_ITEMS = [
  { label: "Overview", icon: "◐" },
  { label: "Orders", icon: "▤" },
  { label: "Products", icon: "◆" },
];

export default function Sidebar() {
  const router = useRouter();

  function handleSignOut() {
    clearToken();
    router.push("/login");
  }

  return (
    <aside className="hidden md:flex md:w-56 shrink-0 flex-col border-r border-border bg-panel px-4 py-6">
      <div className="flex items-center gap-2 px-2 mb-8">
        <span className="w-2.5 h-2.5 rounded-full bg-amber animate-pulse-dot" aria-hidden="true" />
        <span className="font-display text-lg font-medium tracking-tight">Dashboard</span>
      </div>

      <nav aria-label="Primary" className="flex-1">
        <ul className="space-y-1">
          {NAV_ITEMS.map((item, i) => (
            <li key={item.label}>
              <a
                href="#"
                aria-current={i === 0 ? "page" : undefined}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                  i === 0 ? "bg-panel-alt text-ink" : "text-muted hover:text-ink hover:bg-panel-alt"
                }`}
              >
                <span aria-hidden="true">{item.icon}</span>
                {item.label}
              </a>
            </li>
          ))}
        </ul>
      </nav>

      <button
        onClick={handleSignOut}
        className="text-sm text-muted hover:text-ink text-left px-3 py-2 rounded-lg hover:bg-panel-alt transition-colors"
      >
        Sign out
      </button>
    </aside>
  );
}
