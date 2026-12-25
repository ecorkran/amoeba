import { useId } from "react";

import { hrefOf } from "../address/addresses";
import type { SessionRow } from "../data/schemas";
import { Age } from "../look/Age";
import { Card } from "../look/Card";
import { MarkerState, StateMarker } from "../look/StateMarker";
import { SessionState } from "./SessionState";
import { versionDifferenceOf } from "./version-difference";

/** What stands for the programs of a member in none. */
export const NO_PROGRAM_HEADING = "In no program";

interface SessionCardProps {
  session: SessionRow;
  hubDoorVersion: number;
  hubNow: Date;
  /** Name the programs, where no heading over the card does. */
  withPrograms: boolean;
}

/**
 * One session on the board. The whole card is one link to the session's page, named by its
 * state, member and line; the rest describes it.
 */
export function SessionCard({
  session,
  hubDoorVersion,
  hubNow,
  withPrograms,
}: SessionCardProps): React.JSX.Element {
  const id = useId();
  const { report } = session;
  const line = report?.line ?? null;
  const difference = versionDifferenceOf(session, hubDoorVersion);
  const nameIds = [`${id}-state`, `${id}-member`, ...(line === null ? [] : [`${id}-line`])];
  return (
    <a
      href={hrefOf({ kind: "session", sessionId: session.session_id })}
      aria-labelledby={nameIds.join(" ")}
      aria-describedby={`${id}-rest`}
      className="focus-visible:outline-accent block h-full rounded-lg text-inherit no-underline"
    >
      <Card className="hover:border-accent flex h-full flex-col gap-1">
        <span className="flex flex-wrap items-baseline gap-x-3 text-sm">
          <span id={`${id}-state`}>
            <SessionState report={report} />
          </span>
          {difference === null ? null : <StateMarker state={MarkerState.Attention} text={difference.mark} />}
          {report === null ? null : (
            <span className="text-muted ml-auto">
              <Age since={report.reported_at} hubNow={hubNow} after="ago" />
            </span>
          )}
        </span>
        <span id={`${id}-member`} className="font-medium wrap-anywhere">
          {session.member_name}
        </span>
        {line === null ? null : (
          <span id={`${id}-line`} className="line-clamp-2 text-sm wrap-anywhere">
            {line}
          </span>
        )}
        <span id={`${id}-rest`} className="text-muted mt-auto flex flex-col text-sm wrap-anywhere">
          {difference === null ? null : <span className="text-warn-text">{difference.advice}</span>}
          <span>
            {session.client} · {session.machine} ·{" "}
            <Age since={session.started_at} hubNow={hubNow} before="up" />
          </span>
          {withPrograms ? <span>{session.programs.join(", ") || NO_PROGRAM_HEADING}</span> : null}
        </span>
      </Card>
    </a>
  );
}
