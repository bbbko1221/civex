"use client";

import {cn} from "@/lib/utils";

type ToggleProps = {
  enabled: boolean;
  onChange: (enabled: boolean) => void;
  disabled?: boolean;
  size?: "sm" | "md";
  label?: string;
  description?: string;
};

export function Toggle({enabled, onChange, disabled = false, size = "md", label, description}: ToggleProps) {
  const sizes = {
    sm: {track: "w-8 h-4", thumb: "w-3 h-3", translate: "translate-x-4"},
    md: {track: "w-11 h-6", thumb: "w-5 h-5", translate: "translate-x-5"},
  };
  const s = sizes[size];

  return (
    <button
      type="button"
      role="switch"
      aria-checked={enabled}
      disabled={disabled}
      onClick={() => !disabled && onChange(!enabled)}
      className={cn(
        "flex items-center gap-3 text-left",
        disabled && "opacity-50 cursor-not-allowed"
      )}
    >
      <span
        className={cn(
          "relative inline-flex shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/50",
          s.track,
          enabled ? "bg-primary" : "bg-border",
          disabled && "cursor-not-allowed"
        )}
      >
        <span
          className={cn(
            "pointer-events-none inline-block rounded-full bg-white shadow-lg ring-0 transition duration-200 ease-in-out",
            s.thumb,
            enabled ? s.translate : "translate-x-0",
            "mt-0.5 ml-0.5"
          )}
        />
      </span>
      {(label || description) && (
        <span className="flex flex-col">
          {label && <span className="text-sm font-medium">{label}</span>}
          {description && <span className="text-xs text-muted-foreground">{description}</span>}
        </span>
      )}
    </button>
  );
}
