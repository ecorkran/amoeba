import type { KeyboardEvent, ReactNode, SyntheticEvent } from "react";

import { MESSAGE_MAX_CHARS } from "../data/constants";
import { sendMessage } from "../data/message-writes";
import { Button } from "../look/Button";
import { blankDraft, mayBeStored, Purpose, shownQuestion, unansweredAfter, useMessageDrafts, type DraftPlace, type MessageDraft } from "./message-drafts";
import { failureWords } from "./words";

/** The box says how many characters are left once there are no more than this. */
const COUNT_SHOWN_FROM = 200;
const MAY_BE_SENT = "It may have been sent.";
const EARLIER_MAY_BE_SENT = "An earlier press of Send got no answer, and that message may have been sent.";
const PRESS_AGAIN = "If you are not sure, press Send again: the same text is stored only once.";

/** The characters as the hub counts them, which is not how a string's `length` does. */
function charactersLeft(text: string): number {
  return MESSAGE_MAX_CHARS - Array.from(text).length;
}

function Left({ left }: { left: number }): React.JSX.Element | null {
  if (left > COUNT_SHOWN_FROM) return null;
  if (left < 0) {
    return (
      <span className="text-warn-text text-sm">
        {-left} over the limit of {MESSAGE_MAX_CHARS} characters
      </span>
    );
  }
  return <span className="text-muted text-sm">{left} characters left</span>;
}

function Outcome({ draft }: { draft: MessageDraft }): React.JSX.Element | null {
  const { outcome } = draft;
  if (outcome === null) return null;
  if (outcome.kind === "sent") {
    return (
      <p role="status" className="m-0">
        Sent, as said {outcome.message.said}.
      </p>
    );
  }
  const again = mayBeStored(draft) ? ` ${PRESS_AGAIN}` : "";
  // What was refused is this press only: an earlier one may be stored all the same.
  const earlier = outcome.kind !== "unknown" && draft.unanswered.length > 0;
  return (
    <div role="alert" className="wrap-anywhere">
      <p className="m-0">{failureWords(outcome, MAY_BE_SENT + again)}</p>
      {earlier ? <p className="m-0">{EARLIER_MAY_BE_SENT + again}</p> : null}
    </div>
  );
}

function Answering({ question, onClear }: { question: string; onClear: (() => void) | null }): React.JSX.Element {
  return (
    <div className="flex items-baseline justify-between gap-3">
      <p className="m-0 min-w-0 whitespace-pre-wrap wrap-anywhere">
        <span className="text-muted">Answering:</span> {question}
      </p>
      {onClear === null ? null : (
        <Button aria-label="Clear the line it answers" onClick={onClear}>
          Clear
        </Button>
      )}
    </div>
  );
}

interface MessageFormProps {
  place: DraftPlace;
  label: string;
  /** The line the session waits with now, which a message written to it answers; null for none. */
  asks: string | null;
  /** Why it cannot be sent now, in words; null when it can. The text stays. It does not hold off a repeat. */
  held: string | null;
  /** What stands between the box and Send: when it is seen, or the session to pick. */
  children?: ReactNode;
}

/**
 * The box: for writing to a session, and for sending an undelivered message again. Its text is
 * the draft of its place, so a read neither clears it nor moves the focus, and the line it
 * answers is the one that was there when the user began to type. Nothing is sent but by a press.
 */
export function MessageForm({ place, label, asks, held, children }: MessageFormProps): React.JSX.Element {
  const { drafts, type, change, close } = useMessageDrafts();
  const draft = drafts.get(place.id) ?? blankDraft(place);
  const { text, key, sending, outcome } = draft;
  const session = place.purpose === Purpose.Write ? place.id : draft.picked;
  const question = place.purpose === Purpose.Write ? shownQuestion(draft, asks) : null;
  const resending = place.purpose === Purpose.Resend;
  const left = charactersLeft(text);
  // The same press again is answered by the hub also when the session or the entry has gone.
  const heldNow = mayBeStored(draft) ? null : held;
  const canSend = heldNow === null && session !== null && !sending && text.trim() !== "" && left >= 0;
  const send = (): void => {
    if (!canSend) return;
    change(place, { sending: true, outcome: null });
    const replaces = place.purpose === Purpose.Resend ? place.id : null;
    void sendMessage({ session, text, question, key, replaces }).then((came) => {
      const emptied = came.kind === "sent" ? { text: "" } : {};
      change(place, { ...emptied, unanswered: unansweredAfter(came, draft), sending: false, outcome: came });
    });
  };
  const submit = (event: SyntheticEvent): void => {
    event.preventDefault();
    send();
  };
  const sendByKeys = (event: KeyboardEvent): void => {
    if (event.key !== "Enter" || !(event.metaKey || event.ctrlKey)) return;
    event.preventDefault();
    send();
  };
  if (resending && outcome?.kind === "sent") {
    return (
      <div className="flex flex-col items-start gap-2">
        <Outcome draft={draft} />
        <Button
          onClick={() => {
            close(place);
          }}
        >
          Close
        </Button>
      </div>
    );
  }
  return (
    <form aria-label={`${label}: ${place.member}`} onSubmit={submit} className="flex flex-col items-stretch gap-2">
      {question === null ? null : (
        <Answering
          question={question}
          onClear={
            sending
              ? null
              : () => {
                  change(place, { question: null, cleared: question });
                }
          }
        />
      )}
      <label className="flex w-full flex-col gap-1 text-sm">
        {label}
        <textarea
          rows={3}
          value={text}
          readOnly={sending}
          onChange={(event) => {
            type(place, event.target.value, asks);
          }}
          onKeyDown={sendByKeys}
          className="border-border bg-page text-text box-border w-full rounded-md border p-2 font-sans text-base"
        />
      </label>
      {children}
      {heldNow === null ? null : (
        <p role="status" className="text-warn-text m-0">
          {heldNow}
        </p>
      )}
      <div className="flex flex-wrap items-baseline gap-3">
        <Button type="submit" disabled={!canSend} className="border-accent bg-accent-soft font-semibold">
          Send
        </Button>
        {(held === null && !resending) || sending ? null : (
          <Button
            onClick={() => {
              close(place);
            }}
          >
            {held === null ? "Do not send it" : "Discard the text"}
          </Button>
        )}
        <Left left={left} />
        {sending ? <span className="text-muted text-sm">Sending…</span> : null}
      </div>
      <Outcome draft={draft} />
    </form>
  );
}
