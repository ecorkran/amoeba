import { hrefOf } from "../address/addresses";
import type { ReadResult } from "../data/reads";
import type { SessionRow, SessionsView } from "../data/schemas";
import { cn } from "../look/cn";
import { Section } from "../look/Section";
import { byProgram, byState, type BoardLayout, type BoardState } from "./layout";
import { NO_PROGRAM_HEADING, SessionCard } from "./SessionCard";
import { STATE_LOOK } from "./SessionState";

const LAYOUTS: readonly { layout: BoardLayout; text: string }[] = [
  { layout: "program", text: "By program" },
  { layout: "state", text: "By state" },
];

/** The two arrangements, as links to their addresses. */
function LayoutSwitch({ layout: shown }: { layout: BoardLayout }): React.JSX.Element {
  return (
    <nav aria-label="Arrange the sessions" className="flex gap-2 text-sm">
      {LAYOUTS.map(({ layout, text }) => (
        <a
          key={layout}
          href={hrefOf({ kind: "board", layout })}
          aria-current={layout === shown ? "page" : undefined}
          className={cn(
            "border-border rounded-md border px-3 py-1 text-inherit no-underline",
            layout === shown && "border-accent bg-accent-soft font-semibold",
          )}
        >
          {text}
        </a>
      ))}
    </nav>
  );
}

interface ArrangementProps {
  sessions: readonly SessionRow[];
  hubDoorVersion: number;
  hubNow: Date;
}

interface CardsProps extends ArrangementProps {
  withPrograms: boolean;
  className: string;
}

function Cards({ sessions, className, ...rest }: CardsProps): React.JSX.Element {
  return (
    <ul className={cn("m-0 grid list-none gap-3 p-0", className)}>
      {sessions.map((session) => (
        <li key={session.session_id} className="min-w-0">
          <SessionCard session={session} {...rest} />
        </li>
      ))}
    </ul>
  );
}

function ByProgram({ sessions, ...rest }: ArrangementProps): React.JSX.Element {
  return (
    <div className="flex flex-col gap-5">
      {byProgram(sessions).map((group) => (
        <Section key={group.program ?? ""} title={group.program ?? NO_PROGRAM_HEADING} level={3}>
          {group.machines.map((machine) => (
            <Section key={machine.machine} title={machine.machine} level={4}>
              <Cards
                sessions={machine.sessions}
                withPrograms={false}
                className="sm:grid-cols-2 lg:grid-cols-3"
                {...rest}
              />
            </Section>
          ))}
        </Section>
      ))}
    </div>
  );
}

/** `Waiting on you: 2`. */
function columnTitle(state: BoardState, count: number): string {
  const { text } = STATE_LOOK[state];
  return `${text.charAt(0).toUpperCase()}${text.slice(1)}: ${count.toString()}`;
}

/** Columns side by side where there is room, and under each other in the same order where not. */
function ByState({ sessions, ...rest }: ArrangementProps): React.JSX.Element {
  return (
    <div className="grid gap-4 lg:grid-cols-5">
      {byState(sessions).map((column) => (
        <Section key={column.state} title={columnTitle(column.state, column.sessions.length)} level={3}>
          {column.sessions.length === 0 ? null : (
            <Cards
              sessions={column.sessions}
              withPrograms
              className="sm:grid-cols-2 lg:grid-cols-1"
              {...rest}
            />
          )}
        </Section>
      ))}
    </div>
  );
}

interface BoardProps {
  read: ReadResult<SessionsView> | undefined;
  layout: BoardLayout;
}

/** The live sessions as cards, in one of the two arrangements (382 D6). */
export function Board({ read, layout }: BoardProps): React.JSX.Element {
  if (read === undefined) {
    return (
      <Section title="Sessions">
        <p className="text-muted m-0">Reading…</p>
      </Section>
    );
  }
  const { sessions, hub_door_version: hubDoorVersion } = read.data;
  const Arrangement = layout === "state" ? ByState : ByProgram;
  return (
    <Section title="Sessions">
      <LayoutSwitch layout={layout} />
      {sessions.length === 0 ? (
        <p className="text-muted m-0">No session is running.</p>
      ) : (
        <Arrangement sessions={sessions} hubDoorVersion={hubDoorVersion} hubNow={read.hubTime} />
      )}
    </Section>
  );
}
