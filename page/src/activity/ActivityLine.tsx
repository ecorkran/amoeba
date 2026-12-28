import { hrefOf } from "../address/addresses";
import type { ActivityFilters } from "../address/filters";
import type { ActivityLineView } from "../data/activity-schemas";
import { ActivityEvent, ActivityKind } from "../data/constants";
import { formatClock } from "../look/format-clock";
import { caseStateWords, lineWords } from "./case-words";
import { EVENTS, plainWords, speakerOf, type Speaker } from "./events";
import { FilterLink, MemberLink } from "./FilterLink";

interface ActivityLineProps {
  line: ActivityLineView;
  /** The filters that are set, which a press on the line adds to. */
  filters: ActivityFilters;
}

/** Whom a message or a standing answer is for: a member, or a program's. */
function Reached({ line: { to, to_program: program }, filters }: ActivityLineProps): React.JSX.Element | null {
  if (to !== null) return <MemberLink member={to} filters={filters} />;
  if (program === null) return null;
  return (
    <>
      program{" "}
      <FilterLink set={{ program }} filters={filters}>
        {program}
      </FilterLink>
    </>
  );
}

/** Who acted and on whom: `amoeba → squadron`, `for program manta`, or the one there is. */
function Parties({ line, filters }: ActivityLineProps): React.JSX.Element | null {
  const { member } = line;
  const reached = line.to === null && line.to_program === null ? null : <Reached line={line} filters={filters} />;
  if (line.event === ActivityEvent.StandingGiven) return <span>for {reached ?? "every member"}</span>;
  if (member === null && reached === null) return null;
  return (
    <span className="wrap-anywhere">
      {member === null ? null : <MemberLink member={member} filters={filters} />}
      {reached === null ? null : <> → {reached}</>}
    </span>
  );
}

function stateWords({ event, kind, state, detail }: ActivityLineView): string | null {
  if (state === null) return null;
  if (kind === ActivityKind.Case) return caseStateWords(event, state, detail);
  const words = plainWords(state);
  return detail === null ? words : `${words} (${detail})`;
}

/** Where it was: the machine, the session, whose page has the rest of it, and the programs. */
function Place({ line, filters }: ActivityLineProps): React.JSX.Element {
  return (
    <>
      {line.machine === null ? null : (
        <span className="wrap-anywhere">
          on{" "}
          <FilterLink set={{ machine: line.machine }} filters={filters}>
            {line.machine}
          </FilterLink>
        </span>
      )}
      {line.session === null ? null : (
        <a href={hrefOf({ kind: "session", sessionId: line.session })} className="text-accent-text">
          its session
        </a>
      )}
      {line.programs.map((program) => (
        <FilterLink key={program} set={{ program }} filters={filters} className="text-muted wrap-anywhere">
          {program}
        </FilterLink>
      ))}
    </>
  );
}

function Spoken({ speaker, text }: { speaker: Speaker | null; text: string | null }): React.JSX.Element | null {
  if (speaker === null || text === null) return null;
  return (
    <p className="m-0 whitespace-pre-wrap wrap-anywhere">
      <span className="text-muted text-sm">{speaker}:</span> {text}
    </p>
  );
}

/** One event: when, what, who, where and how it stands, then its texts, each after whose words it is. */
export function ActivityLine({ line, filters }: ActivityLineProps): React.JSX.Element {
  const { about } = EVENTS[line.event];
  const state = stateWords(line);
  return (
    <li className="border-border flex flex-col gap-1 border-t py-2">
      <div className="flex flex-col gap-x-4 text-sm sm:flex-row sm:items-baseline">
        <a href={hrefOf({ kind: "activity_record", record: `${line.kind}:${line.id}` })} className="text-accent-text shrink-0 font-medium">
          <time dateTime={line.at.toISOString()} className="mr-3">
            {formatClock(line.at)}
          </time>{" "}
          {lineWords(line)}
        </a>
        <div className="flex flex-wrap items-baseline gap-x-4">
          <Parties line={line} filters={filters} />
          <Place line={line} filters={filters} />
          {state === null ? null : <span className="wrap-anywhere">{state}</span>}
        </div>
      </div>
      <Spoken speaker={about} text={line.about} />
      <Spoken speaker={speakerOf(line)} text={line.text} />
    </li>
  );
}
