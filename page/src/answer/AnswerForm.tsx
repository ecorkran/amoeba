import type { ComponentProps, SyntheticEvent } from "react";

import { sendAnswer, sendDismissal, type WriteOutcome } from "../data/writes";
import { cn } from "../look/cn";
import { blankDraft, isKept, isRefusedAgain, isSettled, pauseKey, useDrafts, type AskedQuestion } from "./drafts";
import { Outcome } from "./Outcome";

function Button({ className, ...props }: ComponentProps<"button">): React.JSX.Element {
  return (
    <button
      type="button"
      className={cn(
        "border-border bg-surface text-text cursor-pointer rounded-md border px-3 py-1 font-sans text-base",
        "disabled:cursor-default disabled:opacity-(--dimmed)",
        className,
      )}
      {...props}
    />
  );
}

interface TextFormProps {
  label: string;
  text: string;
  /** What the button that sends it says; `null` when it cannot be sent. */
  send: string | null;
  sending: boolean;
  onText: (text: string) => void;
  onSend: () => void;
}

/** One labelled box and the button that sends it, which a blank box holds off. */
function TextForm({ label, text, send, sending, onText, onSend }: TextFormProps): React.JSX.Element {
  const submit = (event: SyntheticEvent): void => {
    event.preventDefault();
    onSend();
  };
  return (
    <form onSubmit={submit} className="flex flex-col items-start gap-2">
      <label className="flex w-full flex-col gap-1 text-sm">
        {label}
        <textarea
          rows={3}
          value={text}
          readOnly={sending}
          onChange={(event) => {
            onText(event.target.value);
          }}
          className="border-border bg-page text-text box-border w-full rounded-md border p-2 font-sans text-base"
        />
      </label>
      {send === null ? null : (
        <Button
          type="submit"
          disabled={sending || text.trim() === ""}
          className="border-accent bg-accent-soft font-semibold"
        >
          {send}
        </Button>
      )}
    </form>
  );
}

interface AnswerFormProps {
  question: AskedQuestion;
  /** Whether the question still waits, as far as the page knows. */
  waits: boolean;
}

/**
 * Answers or dismisses one question. What is typed, and what came of sending it, is the
 * draft of its run and pause, so a new read changes neither. Dismissing takes two presses:
 * the first asks for the reason. A resume refused again has its form back beside the outcome of
 * the last write, which stays until it is closed.
 */
export function AnswerForm({ question, waits }: AnswerFormProps): React.JSX.Element | null {
  const { drafts, change, close } = useDrafts();
  const draft = drafts.get(pauseKey(question)) ?? blankDraft(question);
  const { answer, reason, dismissing, sending, outcome } = draft;
  const send = (written: Promise<WriteOutcome>): void => {
    change(question, { sending: true, sentSince: question.since, outcome: null });
    void written.then((came) => {
      const sent = isSettled({ outcome: came }) ? { answer: "", reason: "", dismissing: false } : {};
      change(question, { ...sent, sending: false, outcome: came });
    });
  };
  const refusedAgain = isRefusedAgain(draft, question);
  const settled = isSettled(draft) && !refusedAgain;
  const closable = !sending && (settled || refusedAgain || (!waits && isKept(draft)));
  return (
    <div role="group" aria-label={`Answer ${question.runId}`} className="flex flex-col gap-3">
      {outcome === null ? null : <Outcome outcome={outcome} />}
      {refusedAgain && waits ? (
        <p className="text-warn-text m-0">The run has refused its resume again since. You can answer it again.</p>
      ) : null}
      {waits || settled || sending ? null : (
        <p role="status" className="text-warn-text m-0">
          This question no longer waits on you. Your text stays here until you close it.
        </p>
      )}
      {settled ? null : (
        <>
          <TextForm
            label="Your answer"
            text={answer}
            send={waits ? "Send answer" : null}
            sending={sending}
            onText={(text) => {
              change(question, { answer: text });
            }}
            onSend={() => {
              send(sendAnswer(question, answer));
            }}
          />
          {waits ? (
            <Button
              aria-expanded={dismissing}
              disabled={sending}
              className="self-start"
              onClick={() => {
                change(question, { dismissing: !dismissing, reason: "" });
              }}
            >
              {dismissing ? "Do not dismiss" : "Dismiss…"}
            </Button>
          ) : null}
          {dismissing ? (
            <TextForm
              label="Why it is closed without an answer"
              text={reason}
              send={waits ? "Dismiss the question" : null}
              sending={sending}
              onText={(text) => {
                change(question, { reason: text });
              }}
              onSend={() => {
                send(sendDismissal(question, reason));
              }}
            />
          ) : null}
        </>
      )}
      {sending ? <p className="text-muted m-0 text-sm">Sending…</p> : null}
      {closable ? (
        <Button
          className="self-start"
          onClick={() => {
            // What is typed for the new refusal outlives the outcome of the last write.
            if (refusedAgain && waits) change(question, { outcome: null });
            else close(question);
          }}
        >
          Close
        </Button>
      ) : null}
    </div>
  );
}
