import type { ReactNode } from "react";

import { ACTIVITY, type BoardAddress } from "../address/addresses";
import { hasFilters, type ActivityFilters } from "../address/filters";
import { goTo } from "../address/use-address";
import type { ActivityLineView } from "../data/activity-schemas";
import { ActivityOutcome } from "../data/constants";
import type { ActivityRead } from "../data/use-activity";
import type { ActivityReads } from "../data/use-activity-reads";
import { Button } from "../look/Button";
import { Section } from "../look/Section";
import { BackToBoard } from "../panels/BackToBoard";
import { ActivityPart } from "./ActivityPart";
import { Filters } from "./Filters";
import { UnreadPart } from "./UnreadPart";

const NO_LINES: readonly ActivityLineView[] = [];

/** Why there is no line, and the way back to all of them when a filter may be why. */
function NoLines({ filters, children }: { filters: ActivityFilters; children: ReactNode }): React.JSX.Element {
  return (
    <div className="flex flex-col items-start gap-2">
      <p className="m-0 wrap-anywhere">{children}</p>
      {hasFilters(filters) ? (
        <Button
          onClick={() => {
            goTo(ACTIVITY);
          }}
        >
          Clear the filters
        </Button>
      ) : null}
    </div>
  );
}

interface EverythingProps {
  read: ActivityRead;
  filters: ActivityFilters;
  failed: boolean;
}

function Everything({ read, filters, failed }: EverythingProps): React.JSX.Element | null {
  const { result, older } = read;
  if (result === undefined) return failed ? null : <p className="text-muted m-0">Reading…</p>;
  const { data: list, receivedAt, hubTime } = result;
  if (list.outcome === ActivityOutcome.Rejected) return <NoLines filters={filters}>{list.problems.join(" ")}</NoLines>;
  const empty = <NoLines filters={filters}>{hasFilters(filters) ? "Nothing matches." : "Nothing recorded yet."}</NoLines>;
  return (
    <ActivityPart list={list} receivedAt={receivedAt} hubNow={hubTime} older={older} filters={filters} empty={empty} />
  );
}

interface ActivityPageProps {
  reads: ActivityReads;
  filters: ActivityFilters;
  failed: boolean;
  board: BoardAddress;
}

/** What happened across every repo and machine, newest first, after the answers not marked read (384 D4, D6). */
export function ActivityPage({ reads, filters, failed, board }: ActivityPageProps): React.JSX.Element {
  const { activity, unread, menus } = reads;
  const list = activity.result?.data;
  return (
    <>
      <BackToBoard board={board} />
      <UnreadPart
        read={unread}
        filters={filters}
        // Marking changes no line of the list below, so one held open at older lines stays as it is.
        onMarked={() => Promise.all([unread.older.newest(), activity.older.open ? null : activity.refetch()])}
      />
      <Section title="Everything">
        <Filters
          filters={filters}
          menus={menus}
          lines={list?.outcome === ActivityOutcome.Listed ? list.lines : NO_LINES}
        />
        <Everything read={activity} filters={filters} failed={failed} />
      </Section>
    </>
  );
}
