import { hrefOf } from "../address/addresses";
import type { WriteOutcome } from "../data/writes";
import { Age } from "../look/Age";
import { isSettled } from "./drafts";
import { AFTER_WORDS, stillOpenWords } from "./words";

function Command({ children }: { children: string }): React.JSX.Element {
  return <code className="font-mono wrap-anywhere">{children}</code>;
}

function Recorded({ outcome }: { outcome: Extract<WriteOutcome, { kind: "recorded" }> }): React.JSX.Element {
  const { number, waitsFor, undelivered, hubTime } = outcome;
  return (
    <>
      <p className="m-0 wrap-anywhere">
        <span className="font-semibold">Recorded as answer {number}</span>
        {undelivered === null ? "." : `, but it cannot be handed over: ${undelivered}.`}
        {waitsFor === null ? null : ` ${waitsFor.machine} hands it to the run at its next call.`}
        {waitsFor === null || waitsFor.lastCalledAt === null ? null : (
          <>
            {" "}
            <Age since={waitsFor.lastCalledAt} hubNow={hubTime} before="It last called" after="ago." />
          </>
        )}
      </p>
      <p className="text-muted m-0 text-sm">
        Later questions may be answered from it. To stop that, run on any machine:{" "}
        <Command>{`amoeba retract ${number.toString()}`}</Command>
      </p>
    </>
  );
}

function CaseAnswered({ outcome }: { outcome: Extract<WriteOutcome, { kind: "case_answered" }> }): React.JSX.Element {
  const said = outcome.said.toString();
  return (
    <p className="m-0 wrap-anywhere">
      <span className="font-semibold">Recorded as </span>
      <a href={hrefOf({ kind: "activity_record", record: `said:${said}` })} className="text-accent-text font-semibold">
        said {said}
      </a>
      . {AFTER_WORDS[outcome.writing]}
      {outcome.staysOpen ? ` ${stillOpenWords(outcome.writing)}` : null}
    </p>
  );
}

/** What became of a dismissed question. */
function dismissedWords({ before, subject }: Extract<WriteOutcome, { kind: "dismissed" }>): string {
  if (before) return "It was closed already.";
  return subject === "case" ? "Dismissed. Nobody was told." : "Dismissed. The run stays paused in Squadron.";
}

/** What became of a mandate that was stopped. */
function stoppedWords({ before, run }: Extract<WriteOutcome, { kind: "stopped" }>): string {
  const goesOn = run === null ? "" : ` Its run ${run} goes on by itself.`;
  return (before ? "It had ended already." : "Stopped. No next step is started.") + goesOn;
}

function wordsOf(outcome: Exclude<WriteOutcome, { kind: "recorded" | "case_answered" }>): React.JSX.Element {
  switch (outcome.kind) {
    case "dismissed":
      return <>{dismissedWords(outcome)}</>;
    case "stopped":
      return <>{stoppedWords(outcome)}</>;
    case "not_taken":
      return <>The hub did not take it, and nothing was written: {outcome.message}</>;
    case "signed_out":
      return (
        <>
          Nothing was written: you are signed out. Run <Command>amoeba view</Command> to sign in, then send it again
          from here.
        </>
      );
    case "unknown":
      return (
        <>
          No answer from the hub: {outcome.reason}. It may have been recorded. Nothing is sent again unless you send
          it.
        </>
      );
  }
}

/** What a write came to, in words, said to a screen reader as it arrives. */
export function Outcome({ outcome }: { outcome: WriteOutcome }): React.JSX.Element {
  return (
    <div role={isSettled({ outcome }) ? "status" : "alert"} className="flex flex-col gap-1">
      {outcome.kind === "recorded" ? (
        <Recorded outcome={outcome} />
      ) : outcome.kind === "case_answered" ? (
        <CaseAnswered outcome={outcome} />
      ) : (
        <p className="m-0 wrap-anywhere">{wordsOf(outcome)}</p>
      )}
    </div>
  );
}
