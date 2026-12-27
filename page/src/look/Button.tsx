import type { ComponentProps } from "react";

import { cn } from "./cn";

/** A plain button; a class passed to it wins over its own. */
export function Button({ className, ...props }: ComponentProps<"button">): React.JSX.Element {
  return (
    <button
      type="button"
      className={cn(
        "border-border bg-surface text-text cursor-pointer rounded-md border px-3 py-1 font-sans text-base",
        "disabled:cursor-default disabled:opacity-(--dimmed)",
        className,
      )}
      {...props}
    />
  );
}
