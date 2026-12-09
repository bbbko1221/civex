"use client";

import {createContext, useContext, useState} from "react";
import {cn} from "@/lib/utils";

const TabsContext = createContext<{value: string; onValueChange: (v: string) => void} | null>(null);

function Tabs({value, onValueChange, children, className}: { value: string; onValueChange: (v: string) => void; children: React.ReactNode; className?: string }) {
  return (
    <TabsContext.Provider value={{value, onValueChange}}>
      <div className={cn("w-full", className)}>{children}</div>
    </TabsContext.Provider>
  );
}

function TabsList({children, className}: { children: React.ReactNode; className?: string }) {
  return <div className={cn("flex items-center gap-1", className)} role="tablist">{children}</div>;
}

function TabsTrigger({value, children, className}: { value: string; children: React.ReactNode; className?: string }) {
  const ctx = useContext(TabsContext);
  const isActive = ctx?.value === value;
  return (
    <button
      type="button"
      role="tab"
      aria-selected={isActive}
      onClick={() => ctx?.onValueChange(value)}
      className={cn(
        "flex-1 rounded-md px-3 py-1.5 text-xs font-medium transition-colors",
        isActive ? "bg-border text-foreground" : "text-muted-foreground hover:bg-surface-elevated hover:text-foreground",
        className
      )}
    >
      {children}
    </button>
  );
}

function TabsContent({value, children, className}: { value: string; children: React.ReactNode; className?: string }) {
  const ctx = useContext(TabsContext);
  if (ctx?.value !== value) return null;
  return <div className={cn("mt-2", className)} role="tabpanel">{children}</div>;
}

export {Tabs, TabsList, TabsTrigger, TabsContent};
