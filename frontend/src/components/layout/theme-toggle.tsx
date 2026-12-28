"use client";

import { Moon, Sun } from "lucide-react";

export function ThemeToggle() {
  return (
    <button
      type="button"
      aria-label="Toggle light and dark theme"
      title="Toggle light and dark theme"
      onClick={() => {
        const root = document.documentElement;
        const nextDark = !root.classList.contains("dark");
        root.classList.toggle("dark", nextDark);
        try {
          window.localStorage.setItem(
            "aura_royale_theme",
            nextDark ? "dark" : "light",
          );
        } catch {
          return;
        }
      }}
      className="inline-flex size-8 shrink-0 items-center justify-center rounded-full text-muted-foreground outline-none transition-colors hover:bg-muted hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
    >
      <Sun className="size-4 dark:hidden" />
      <Moon className="hidden size-4 dark:block" />
    </button>
  );
}
