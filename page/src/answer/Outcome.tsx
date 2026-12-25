import type { WriteOutcome } from "../data/writes";
import { Age } from "../look/Age";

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

function wordsOf(outcome: Exclude<WriteOutcome, { kind: "recorded" }>): React.JSX.Element {
  switch (outcome.kind) {
    case "dismissed":
      return <>{outcome.before ? "It was closed already." : "Dismissed. The run stays paused in Squadron."}</>;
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
  const over = outcome.kind === "recorded" || outcome.kind === "dismissed";
  return (
    <div role={over ? "status" : "alert"} className="flex flex-col gap-1">
      {outcome.kind === "recorded" ? (
        <Recorded outcome={outcome} />
      ) : (
        <p className="m-0 wrap-anywhere">{wordsOf(outcome)}</p>
      )}
    </div>
  );
}
