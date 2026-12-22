import type { ComponentProps } from "react";

import { cn } from "./cn";

/** A raised panel: manta-templates' `Card`, cut to its one part and read from tokens.css. */
export function Card({ className, ...props }: ComponentProps<"div">): React.JSX.Element {
  return (
    <div
      data-slot="card"
      className={cn(
        "bg-surface text-text border-border rounded-lg border p-4 shadow-card",
        className,
      )}
      {...props}
    />
  );
}
