import type { ReadResult } from "../data/reads";
import type { SessionRow, SessionsView } from "../data/schemas";
import { Age } from "../look/Age";
import { ListRow } from "../look/ListRow";
import { Section } from "../look/Section";
import { MarkerState, StateMarker } from "../look/StateMarker";
import { groupSessions } from "./group-sessions";
import { SessionReport } from "./SessionReport";

/** The heading of the group of members who are in no program. */
export const NO_PROGRAM_HEADING = "In no program";

function SessionLine({ session, hubNow }: { session: SessionRow; hubNow: Date }): React.JSX.Element {
  return (
    <ListRow
      title={session.member_name}
      detail={
        <>
          <span className="block">
            <SessionReport report={session.report} hubNow={hubNow} />
          </span>
          <span className="mr-4">{session.client}</span>
          <span className="font-mono">{session.directory}</span>
        </>
      }
      trailing={
        <>
          <Age since={session.started_at} hubNow={hubNow} before="up" />
          {session.behind ? (
            <>
              {" "}
              <StateMarker state={MarkerState.Attention} text="behind" />
            </>
          ) : null}
        </>
      }
    />
  );
}

/** The live sessions, by program, then machine. */
export function SessionsPanel({ read }: { read: ReadResult<SessionsView> | undefined }): React.JSX.Element {
  if (read === undefined) {
    return (
      <Section title="Sessions">
        <p className="text-muted m-0">Reading…</p>
      </Section>
    );
  }
  const groups = groupSessions(read.data.sessions);
  return (
    <Section title="Sessions">
      {groups.length === 0 ? <p className="text-muted m-0">No sessions.</p> : null}
      {groups.map((group) => (
        <Section key={group.program ?? ""} title={group.program ?? NO_PROGRAM_HEADING} level={3}>
          {group.machines.map((machine) => (
            <Section key={machine.machine} title={machine.machine} level={4} list>
              {machine.sessions.map((session) => (
                <SessionLine key={session.session_id} session={session} hubNow={read.hubTime} />
              ))}
            </Section>
          ))}
        </Section>
      ))}
    </Section>
  );
}
