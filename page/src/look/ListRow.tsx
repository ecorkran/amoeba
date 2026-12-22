import type { ReactNode } from "react";

import { cn } from "./cn";

interface ListRowProps {
  /** The row's name. */
  title: ReactNode;
  /** The rest of the row: versions, client, directory, ages. */
  detail?: ReactNode;
  /** What sits at the row's end, such as a state marker. */
  trailing?: ReactNode;
  className?: string;
}

/**
 * One row of a list. On a phone's width it stacks to two lines: the name with the marker
 * at its end, then the detail under it. From `sm` up it is one line of three columns.
 */
export function ListRow({ title, detail, trailing, className }: ListRowProps): React.JSX.Element {
  return (
    <li
      className={cn(
        "grid grid-cols-[1fr_auto] items-baseline gap-x-4 gap-y-1 py-1",
        "sm:grid-cols-[minmax(8rem,12rem)_1fr_auto]",
        className,
      )}
    >
      <span className="min-w-0 font-medium break-words">{title}</span>
      <span className="text-muted order-last col-span-2 min-w-0 text-sm break-words sm:order-none sm:col-span-1">
        {detail}
      </span>
      <span className="text-sm">{trailing}</span>
    </li>
  );
}
