import {cn} from "@/lib/utils";

function Badge({className, variant = "default", ...props}: React.HTMLAttributes<HTMLDivElement> & {
  variant?: "default" | "success" | "warning" | "danger" | "purple" | "cyan";
}) {
  const variants = {
    default: "border-transparent bg-primary/10 text-primary",
    success: "border-transparent bg-success/10 text-success",
    warning: "border-transparent bg-warning/10 text-warning",
    danger: "border-transparent bg-danger/10 text-danger",
    purple: "border-transparent bg-purple/10 text-purple",
    cyan: "border-transparent bg-cyan/10 text-cyan",
  };

  return (
    <div
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
        variants[variant],
        className
      )}
      {...props}
    />
  );
}

export {Badge};
