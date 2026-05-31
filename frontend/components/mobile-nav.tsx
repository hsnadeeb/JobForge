"use client";

import { Sparkles, Menu } from "lucide-react";

export function MobileNav() {
  function openSidebar() {
    const event = new CustomEvent("toggle-mobile-sidebar");
    window.dispatchEvent(event);
  }

  return (
    <div className="flex items-center gap-3 p-4 border-b border-border lg:hidden bg-card">
      <button
        onClick={openSidebar}
        className="p-2 -ml-2 rounded-lg hover:bg-accent"
      >
        <Menu className="h-5 w-5" />
      </button>
      <div className="flex items-center gap-2">
        <Sparkles className="h-5 w-5 text-primary" />
        <span className="font-bold text-lg">JobForge</span>
      </div>
    </div>
  );
}
