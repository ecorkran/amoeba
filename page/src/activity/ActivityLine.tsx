import { hrefOf } from "../address/addresses";
import type { ActivityLineView } from "../data/activity-schemas";
import { ActivityEvent } from "../data/constants";
import { formatClock } from "../look/format-clock";
import { EVENTS, speakerOf, type Speaker } from "./events";

/** Who acted and on whom: `amoeba → squadron`, `for program manta`, or the one there is. */
function Parties({ line }: { line: ActivityLineView }): React.JSX.Element | null {
  const { member, to, to_program: program } = line;
  const reached = to !== null ? to.name : program === null ? null : `program ${program}`;
  if (line.event === ActivityEvent.StandingGiven) return <span>for {reached ?? "every member"}</span>;
  if (member === null && reached === null) return null;
  return (
    <span className="wrap-anywhere">
      {member?.name}
      {reached === null ? null : ` → ${reached}`}
    </span>
  );
}

function stateWords({ state, detail }: ActivityLineView): string | null {
  if (state === null) return null;
  const words = state.replaceAll("_", " ");
  return detail === null ? words : `${words} (${detail})`;
}

/** Where it was: the machine, the session, whose page has the rest of it, and the programs. */
function Place({ line }: { line: ActivityLineView }): React.JSX.Element {
  return (
    <>
      {line.machine === null ? null : <span className="wrap-anywhere">on {line.machine}</span>}
      {line.session === null ? null : (
        <a href={hrefOf({ kind: "session", sessionId: line.session })} className="text-accent-text">
          its session
        </a>
      )}
      {line.programs.length === 0 ? null : <span className="text-muted wrap-anywhere">{line.programs.join(", ")}</span>}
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
export function ActivityLine({ line }: { line: ActivityLineView }): React.JSX.Element {
  const { words, about } = EVENTS[line.event];
  const state = stateWords(line);
  return (
    <li className="border-border flex flex-col gap-1 border-t py-2">
      <div className="flex flex-col gap-x-4 text-sm sm:flex-row sm:items-baseline">
        <a href={hrefOf({ kind: "activity_record", record: `${line.kind}:${line.id}` })} className="text-accent-text shrink-0 font-medium">
          <time dateTime={line.at.toISOString()} className="mr-3">
            {formatClock(line.at)}
          </time>
          {words}
        </a>
        <div className="flex flex-wrap items-baseline gap-x-4">
          <Parties line={line} />
          <Place line={line} />
          {state === null ? null : <span className="wrap-anywhere">{state}</span>}
        </div>
      </div>
      <Spoken speaker={about} text={line.about} />
      <Spoken speaker={speakerOf(line)} text={line.text} />
    </li>
  );
}
