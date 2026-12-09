import * as React from "react";
import {cn} from "@/lib/utils";

function Button({className, variant = "default", size = "default", ...props}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "default" | "success" | "warning" | "danger" | "ghost" | "outline";
  size?: "default" | "sm" | "lg" | "icon";
}) {
  const variants = {
    default: "bg-primary text-primary-foreground hover:bg-primary/90",
    success: "bg-success text-white hover:bg-success/90",
    warning: "bg-warning text-white hover:bg-warning/90",
    danger: "bg-danger text-white hover:bg-danger/90",
    ghost: "hover:bg-surface-elevated",
    outline: "border border-border bg-transparent hover:bg-surface-elevated",
  };

  const sizes = {
    default: "h-9 px-4 py-2",
    sm: "h-8 rounded-md px-3 text-xs",
    lg: "h-10 rounded-md px-8",
    icon: "h-9 w-9",
  };

  return (
    <button
      className={cn(
        "inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50",
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    />
  );
}

export {Button};
