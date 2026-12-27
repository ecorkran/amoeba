import type { ReactNode } from "react";

import { hrefOf } from "../address/addresses";
import { NO_PROGRAM_HEADING } from "../board/SessionCard";
import { NeedsYouKind } from "../data/constants";
import type { NeedsYouEntry, NeedsYouRun } from "../data/needs-you-schemas";
import type { UserMessage } from "../data/message-schemas";
import { Age } from "../look/Age";
import { Moment } from "../look/Moment";
import { MessageTexts } from "../message/MessageTexts";
import { UNDELIVERED_WORDS } from "../message/words";
import { KIND_WORDS, NO_AGE, NO_MACHINE, NO_MEMBER, NO_SESSION_LINE, NO_STOP_REASON } from "./words";

interface EntryHeadProps {
  entry: NeedsYouEntry;
  hubNow: Date;
}

function reasonOf({ waiting_reason: reason, waiting_detail: detail }: NeedsYouRun): string | null {
  if (reason === null) return null;
  return detail === null ? reason : `${reason}: ${detail}`;
}

/** What is known of the run, each fact on its own line. What does not apply is left out. */
function RunFacts({ run }: { run: NeedsYouRun }): React.JSX.Element | null {
  const facts: readonly [string, string | null][] = [
    ["reason", reasonOf(run)],
    ["stopped at", run.checkpoint_kind],
    ["pipeline", run.pipeline],
    ["your answer", run.answer],
    ["refused", run.resume_detail],
    ["problem", run.problem],
  ];
  const known = facts.filter(([, text]) => text !== null);
  if (known.length === 0) return null;
  return (
    <ul className="m-0 flex list-none flex-col p-0 text-sm">
      {known.map(([label, text]) => (
        <li key={label} className="whitespace-pre-wrap wrap-anywhere">
          <span className="text-muted">{label}:</span> {text}
        </li>
      ))}
    </ul>
  );
}

/** What stands for the text of an entry that has none; `null` when its problem says why. */
function noTextOf(entry: NeedsYouEntry): string | null {
  if (entry.kind === NeedsYouKind.Session) return NO_SESSION_LINE;
  if (entry.kind === NeedsYouKind.UndeliveredMessage) return null;
  return entry.run.problem === null ? NO_STOP_REASON : null;
}

function EntryText({ entry }: { entry: NeedsYouEntry }): React.JSX.Element | null {
  if (entry.text !== null) return <p className="m-0 whitespace-pre-wrap wrap-anywhere">{entry.text}</p>;
  const missing = noTextOf(entry);
  return missing === null ? null : <p className="text-muted m-0">{missing}</p>;
}

/** Where a waiting session is answered: in its own window. */
function AnswerThere({ entry }: { entry: Extract<NeedsYouEntry, { kind: "session" }> }): React.JSX.Element {
  const { session, machine } = entry;
  return (
    <p className="m-0 text-sm wrap-anywhere">
      Answer it in <a href={hrefOf({ kind: "session", sessionId: session.session_id })} className="text-accent-text">that session</a>:{" "}
      {session.client} on {machine}, <span className="font-mono">{session.directory}</span>
    </p>
  );
}

function Where({ children }: { children: ReactNode }): React.JSX.Element {
  return <p className="text-muted m-0 text-sm wrap-anywhere">{children}</p>;
}

/** What the user wrote, and what is known of why it was not answered (386 D4). */
function Undelivered({ message, hubNow }: { message: UserMessage; hubNow: Date }): React.JSX.Element {
  return (
    <>
      <p className="m-0">{UNDELIVERED_WORDS}</p>
      <p className="text-muted m-0 text-sm">
        said {message.said} · <Moment at={message.created_at} hubNow={hubNow} />
      </p>
      <MessageTexts message={message} />
    </>
  );
}

function EntryDetail({ entry, hubNow }: EntryHeadProps): React.JSX.Element | null {
  switch (entry.kind) {
    case NeedsYouKind.Session:
      return <AnswerThere entry={entry} />;
    case NeedsYouKind.UndeliveredMessage:
      return <Undelivered message={entry.message} hubNow={hubNow} />;
    case NeedsYouKind.Question:
    case NeedsYouKind.RefusedResume:
    case NeedsYouKind.PausedRun:
      return <RunFacts run={entry.run} />;
  }
}

/** Who and what waits, since when and where, and in what words: everything but what clears it. */
export function EntryHead({ entry, hubNow }: EntryHeadProps): React.JSX.Element {
  const run = "run" in entry ? entry.run : null;
  return (
    <div className="flex flex-col gap-1">
      <div className="flex flex-wrap items-baseline gap-x-3 text-sm">
        <span className="text-warn-text font-semibold">{KIND_WORDS[entry.kind]}</span>
        <span className="font-medium wrap-anywhere">{entry.member?.name ?? NO_MEMBER}</span>
        <span className="wrap-anywhere">{entry.machine === null ? NO_MACHINE : `on ${entry.machine}`}</span>
        <span className="text-muted ml-auto">
          {entry.since === null ? NO_AGE : <Age since={entry.since} hubNow={hubNow} after="ago" />}
        </span>
      </div>
      <EntryText entry={entry} />
      <EntryDetail entry={entry} hubNow={hubNow} />
      <Where>
        {run === null ? null : (
          <>
            <span className="font-mono">{run.run_id}</span>
            {run.slice_label === null ? null : ` · ${run.slice_label}`}
            {run.directory === null ? null : <> · <span className="font-mono">{run.directory}</span></>} ·{" "}
          </>
        )}
        {entry.programs.join(", ") || NO_PROGRAM_HEADING}
      </Where>
    </div>
  );
}
