import type { ReactNode } from "react";

import { NO_PROGRAM_HEADING } from "../board/SessionCard";
import { SessionState } from "../board/SessionState";
import { versionDifferenceOf } from "../board/version-difference";
import type { EndedSessionView, ShownSession } from "../data/session-schemas";
import { Age } from "../look/Age";
import { Moment } from "../look/Moment";
import { MarkerState, StateMarker } from "../look/StateMarker";

function MemberHeading({ children }: { children: ReactNode }): React.JSX.Element {
  return <h2 className="m-0 text-lg font-semibold wrap-anywhere">{children}</h2>;
}

/** A running session: the member, its state and line, and where it runs (382 UI Specifications). */
export function RunningHeader({ view, hubNow }: { view: ShownSession; hubNow: Date }): React.JSX.Element {
  const { session } = view;
  const { report } = session;
  const difference = versionDifferenceOf(session, view.hub_door_version);
  return (
    <header className="flex flex-col gap-1">
      <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
        <MemberHeading>{session.member_name}</MemberHeading>
        <SessionState report={report} />
        {difference === null ? null : <StateMarker state={MarkerState.Attention} text={difference.mark} />}
        {report === null ? null : (
          <span className="text-muted text-sm">
            <Age since={report.reported_at} hubNow={hubNow} after="ago" />
          </span>
        )}
      </div>
      {report === null || report.line === null ? null : (
        <p className="m-0 whitespace-pre-wrap wrap-anywhere">{report.line}</p>
      )}
      {difference === null ? null : <p className="text-warn-text m-0 text-sm">{difference.advice}</p>}
      <p className="text-muted m-0 text-sm wrap-anywhere">
        {session.client} · {session.machine} · <span className="font-mono">{session.directory}</span> ·{" "}
        <Age since={session.started_at} hubNow={hubNow} before="up" /> ·{" "}
        {session.programs.join(", ") || NO_PROGRAM_HEADING}
      </p>
    </header>
  );
}

/** A session that is not running: who it was, and when it last reported. */
export function EndedHeader({ view, hubNow }: { view: EndedSessionView; hubNow: Date }): React.JSX.Element {
  const { ended } = view;
  return (
    <header className="flex flex-col gap-1">
      <MemberHeading>{ended.member_name ?? ended.member_id}</MemberHeading>
      <p className="m-0 font-medium">This session is not running.</p>
      <p className="text-muted m-0 text-sm wrap-anywhere">
        {ended.machine} ·{" "}
        {ended.last_reported_at === null ? (
          "never reported"
        ) : (
          <>
            last reported <Moment at={ended.last_reported_at} hubNow={hubNow} />,{" "}
            <Age since={ended.last_reported_at} hubNow={hubNow} after="ago" />
          </>
        )}
      </p>
    </header>
  );
}
