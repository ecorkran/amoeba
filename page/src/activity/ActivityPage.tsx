import type { ReactNode } from "react";

import { ACTIVITY, type BoardAddress } from "../address/addresses";
import { hasFilters, type ActivityFilters } from "../address/filters";
import { goTo } from "../address/use-address";
import { ActivityOutcome } from "../data/constants";
import type { ActivityRead } from "../data/use-activity";
import { Button } from "../look/Button";
import { Section } from "../look/Section";
import { BackToBoard } from "../panels/BackToBoard";
import { ActivityPart } from "./ActivityPart";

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
  return <ActivityPart list={list} receivedAt={receivedAt} hubNow={hubTime} older={older} empty={empty} />;
}

interface ActivityPageProps extends EverythingProps {
  board: BoardAddress;
}

/** What happened across every repo and machine, newest first (384 D6). */
export function ActivityPage({ board, ...everything }: ActivityPageProps): React.JSX.Element {
  return (
    <>
      <BackToBoard board={board} />
      <Section title="Everything">
        <Everything {...everything} />
      </Section>
    </>
  );
}
