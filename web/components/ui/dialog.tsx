"use client";

import {createContext, useContext, useState, ReactNode} from "react";
import {cn} from "@/lib/utils";
import {X} from "lucide-react";

interface DialogContextValue {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const DialogContext = createContext<DialogContextValue | null>(null);

function useDialog() {
  const context = useContext(DialogContext);
  if (!context) throw new Error("Dialog components must be used within Dialog");
  return context;
}

function Dialog({open, onOpenChange, children}: { open: boolean; onOpenChange: (open: boolean) => void; children: ReactNode }) {
  return (
    <DialogContext.Provider value={{open, onOpenChange}}>
      {children}
    </DialogContext.Provider>
  );
}

function DialogTrigger({children, className, asChild}: { children: ReactNode; className?: string; asChild?: boolean }) {
  const {onOpenChange} = useDialog();

  if (asChild) {
    return <div className={className} onClick={() => onOpenChange(true)}>{children}</div>;
  }

  return (
    <div className={className} onClick={() => onOpenChange(true)}>
      {children}
    </div>
  );
}

function DialogContent({className, children}: { className?: string; children: ReactNode }) {
  const {open, onOpenChange} = useDialog();

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center" role="dialog" aria-modal="true">
      <div className="fixed inset-0 bg-black/60 backdrop-blur-sm" onClick={() => onOpenChange(false)} />
      <div className={cn("relative z-50 rounded-lg border border-border bg-surface p-6 shadow-lg", className)}>
        <button
          type="button"
          onClick={() => onOpenChange(false)}
          aria-label="Fermer"
          className="absolute right-4 top-4 text-muted-foreground hover:text-foreground"
        >
          <X className="h-4 w-4"/>
        </button>
        {children}
      </div>
    </div>
  );
}

function DialogHeader({children}: { children: ReactNode }) {
  return <div className="mb-4">{children}</div>;
}

function DialogTitle({children, className}: { children: ReactNode; className?: string }) {
  return <h3 className={cn("text-lg font-semibold", className)}>{children}</h3>;
}

function DialogDescription({children}: { children: ReactNode }) {
  return <p className="text-sm text-muted-foreground">{children}</p>;
}

function DialogFooter({children, className}: { children: ReactNode; className?: string }) {
  return <div className={cn("mt-6 flex justify-end gap-2", className)}>{children}</div>;
}

export {Dialog, DialogTrigger, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter};
