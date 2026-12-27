import type { ReactNode } from "react";

import type { ActivityFilters } from "../address/filters";
import type { ActivityListed } from "../data/activity-list";
import type { OlderLines } from "../data/use-activity";
import { Button } from "../look/Button";
import { formatClock } from "../look/format-clock";
import { Moment } from "../look/Moment";
import { ActivityLines } from "./ActivityLines";

/** When the list was read, and the way back to its newest lines once older ones are open. */
function ReadAt({ receivedAt, older }: { receivedAt: number; older: OlderLines }): React.JSX.Element {
  return (
    <div className="flex flex-wrap items-baseline gap-3 text-sm">
      <span className="text-muted">
        Read at {formatClock(new Date(receivedAt))}.{older.open ? " It is not read again while older lines are open." : null}
      </span>
      {older.open ? <Button onClick={() => void older.newest()}>Newest</Button> : null}
    </div>
  );
}

/** What is older than the last line, how far back the hub looked for it, and why it could not be read. */
function Older({ list, older, hubNow }: { list: ActivityListed; older: OlderLines; hubNow: Date }): React.JSX.Element | null {
  if (!list.more) return null;
  return (
    <div className="flex flex-col items-start gap-2">
      {list.lookedBackTo === null ? null : (
        <p className="m-0">
          Looked back to <Moment at={list.lookedBackTo} hubNow={hubNow} /> and found nothing more so far.
        </p>
      )}
      {older.error === null ? null : (
        <p role="alert" className="m-0 wrap-anywhere">
          Older lines could not be read: {older.error.message}
        </p>
      )}
      <Button disabled={older.reading} onClick={older.show}>
        {older.reading ? "Reading…" : "Show older"}
      </Button>
    </div>
  );
}

interface ActivityPartProps {
  list: ActivityListed;
  /** The browser's `Date.now()` when its first page arrived. */
  receivedAt: number;
  /** The hub's time at that page. */
  hubNow: Date;
  older: OlderLines;
  /** The filters that are set, which a press on a line adds to. */
  filters: ActivityFilters;
  /** What stands for a list with no line and nothing older. */
  empty: ReactNode;
}

/** One list of what happened: when it was read, its lines, and the way to older ones. */
export function ActivityPart({ list, receivedAt, hubNow, older, filters, empty }: ActivityPartProps): React.JSX.Element {
  return (
    <div className="flex flex-col gap-3">
      <ReadAt receivedAt={receivedAt} older={older} />
      {list.notices.map((notice) => (
        <p key={notice} className="text-muted m-0 text-sm whitespace-pre-line">
          {notice}
        </p>
      ))}
      <ActivityLines lines={list.lines} hubNow={hubNow} filters={filters} />
      {list.lines.length === 0 && !list.more ? empty : null}
      <Older list={list} older={older} hubNow={hubNow} />
    </div>
  );
}
