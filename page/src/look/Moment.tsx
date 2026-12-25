import { formatMoment } from "./format-moment";

interface MomentProps {
  at: Date;
  /** The hub's time, which says whether `at` was today. */
  hubNow: Date;
}

/** When something happened, on the clock of the browser's machine. */
export function Moment({ at, hubNow }: MomentProps): React.JSX.Element {
  return (
    <time dateTime={at.toISOString()} className="whitespace-nowrap">
      {formatMoment(at, hubNow)}
    </time>
  );
}
