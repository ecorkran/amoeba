import { formatDate } from "./format-date";

interface DayProps {
  at: Date;
  /** The hub's time, which says whether the year goes without saying. */
  hubNow: Date;
  /** Words before the date, such as `changed`. */
  before?: string;
}

/** The day something happened, on the calendar of the browser's machine. */
export function Day({ at, hubNow, before }: DayProps): React.JSX.Element {
  return (
    <time dateTime={at.toISOString()} className="whitespace-nowrap">
      {before === undefined ? "" : `${before} `}
      {formatDate(at, hubNow)}
    </time>
  );
}
