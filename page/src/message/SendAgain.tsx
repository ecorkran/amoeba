import type { UserMessage } from "../data/message-schemas";
import { Button } from "../look/Button";
import { useMessageDrafts, type ResendPlace } from "./message-drafts";
import { ResendForm } from "./ResendForm";
import { useCancel } from "./use-cancel";
import { failureWords } from "./words";

const MAY_BE_DROPPED = "It may have been dropped; the next read shows it.";

interface SendAgainProps {
  place: ResendPlace;
  /** The message as the last read has it; null once it is no longer undelivered. */
  message: UserMessage | null;
}

/**
 * What ends an undelivered message (386 D6): sending it again to a running session of the same
 * member, or dropping it. With no such session it says so, and only dropping is left.
 */
export function SendAgain({ place, message }: SendAgainProps): React.JSX.Element {
  const { drafts, type, close } = useMessageDrafts();
  const draft = drafts.get(place.id);
  const { sending, failure, cancelled, cancel } = useCancel(place.id, () => {
    close(place);
  });
  if (cancelled !== null) {
    return (
      <p role="status" className="m-0">
        Dropped.
      </p>
    );
  }
  const drop = (
    <Button className="self-start" disabled={sending} onClick={cancel}>
      Drop it
    </Button>
  );
  return (
    <div className="flex flex-col gap-3">
      {draft === undefined ? null : <ResendForm place={place} draft={draft} message={message} otherwise={drop} />}
      {draft !== undefined || message === null ? null : (
        <div className="flex flex-wrap gap-3">
          <Button
            disabled={sending}
            onClick={() => {
              type(place, message.text, null);
            }}
          >
            Send it again…
          </Button>
          {drop}
        </div>
      )}
      {message === null || failure === null ? null : (
        <p role="alert" className="m-0 wrap-anywhere">
          {failureWords(failure, MAY_BE_DROPPED)}
        </p>
      )}
    </div>
  );
}
