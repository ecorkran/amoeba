import { UserMessageState } from "../data/constants";
import type { UserMessage } from "../data/message-schemas";
import { Button } from "../look/Button";
import { Moment } from "../look/Moment";
import { MessageTexts } from "./MessageTexts";
import { useCancel } from "./use-cancel";
import { failureWords, MESSAGE_STATE_WORDS, UNDELIVERED_WORDS } from "./words";

const MAY_BE_CANCELLED = "It may have been cancelled; the next read shows it.";

interface MessageRowProps {
  message: UserMessage;
  hubNow: Date;
}

/** Its number, when it was sent, and what became of it since when. */
function MessageHead({ message, hubNow }: MessageRowProps): React.JSX.Element {
  const { said, state, reason, mandate, created_at: sentAt, state_changed_at: since } = message;
  return (
    <span className="text-muted min-w-0 text-sm wrap-anywhere">
      said {said} · <Moment at={sentAt} hubNow={hubNow} /> ·{" "}
      <span className={state === UserMessageState.Open ? "text-accent-text font-semibold" : "font-semibold"}>
        {MESSAGE_STATE_WORDS[state]}
      </span>
      {state === UserMessageState.Open ? null : (
        <>
          {" "}
          <Moment at={since} hubNow={hubNow} />
        </>
      )}
      {reason === null ? null : ` · ${reason}`}
      {mandate === null ? null : ` · gave mandate ${mandate.toString()}`}
    </span>
  );
}

/** One of the user's messages to a session, with Cancel while it is open (386 UI Specifications). */
export function MessageRow({ message, hubNow }: MessageRowProps): React.JSX.Element {
  const { sending, failure, cancelled, cancel } = useCancel(message.id);
  const shown = message.state === UserMessageState.Open ? (cancelled ?? message) : message;
  const open = shown.state === UserMessageState.Open;
  return (
    <li className="flex flex-col gap-2 py-2">
      <div className="flex items-baseline justify-between gap-3">
        <MessageHead message={shown} hubNow={hubNow} />
        {open ? (
          <Button disabled={sending} aria-label={`Cancel message ${shown.said.toString()}`} onClick={cancel}>
            Cancel
          </Button>
        ) : null}
      </div>
      <MessageTexts message={shown} />
      {shown.state === UserMessageState.Undelivered ? <p className="text-muted m-0 text-sm">{UNDELIVERED_WORDS}</p> : null}
      {open && failure !== null ? (
        <p role="alert" className="m-0 wrap-anywhere">
          {failureWords(failure, MAY_BE_CANCELLED)}
        </p>
      ) : null}
    </li>
  );
}
