import type { UserMessage } from "../data/message-schemas";
import type { SessionRow } from "../data/schemas";
import { useSessionsRead } from "../data/use-reads";
import { Button } from "../look/Button";
import { useMessageDrafts, type MessageDraft, type ResendPlace } from "./message-drafts";
import { MessageForm } from "./MessageForm";
import { SessionPicker } from "./SessionPicker";
import { useCancel } from "./use-cancel";
import { failureWords } from "./words";

const MAY_BE_DROPPED = "It may have been dropped; the next read shows it.";
const NO_LONGER_WAITS =
  "This message no longer waits: it was sent again, dropped or answered. Your text stays here until you discard it.";
const PICKED_HAS_ENDED = "The session you picked can no longer be written to. Pick another.";

function noSessionWords(member: string): string {
  return `${member} has no running session that this can be sent to. Start one there to send it, or drop it.`;
}

/** The running sessions of the message's member that would read it; undefined until they are read. */
function targetsOf(message: UserMessage, sessions: readonly SessionRow[] | undefined): readonly SessionRow[] | undefined {
  return sessions?.filter((session) => session.member_id === message.member.id && !session.behind);
}

/** Why the form cannot send now; null when it can, or when only a session is still to be picked. */
function heldWords(
  place: ResendPlace,
  message: UserMessage | null,
  picked: string | null,
  targets: readonly SessionRow[] | undefined,
): string | null {
  if (message === null) return NO_LONGER_WAITS;
  if (targets === undefined) return null;
  if (targets.length === 0) return noSessionWords(place.member);
  return picked === null || targets.some(({ session_id: id }) => id === picked) ? null : PICKED_HAS_ENDED;
}

/** Whether closing the form would lose more than the message's own text. */
function isTouched({ text, sending, outcome }: MessageDraft, message: UserMessage | null): boolean {
  return message === null || text !== message.text || sending || outcome !== null;
}

interface SendAgainProps {
  place: ResendPlace;
  /** The message as the last read has it; null once it is no longer undelivered. */
  message: UserMessage | null;
}

/**
 * What ends an undelivered message (386 D6): sending it again to a running session of the same
 * member, which the user picks, or dropping it. The running sessions are read only while the
 * form is open. With none to send to it says so, and only dropping is left.
 */
export function SendAgain({ place, message }: SendAgainProps): React.JSX.Element {
  const { drafts, type, pick, close } = useMessageDrafts();
  const draft = drafts.get(place.id);
  const { sending, failure, cancelled, cancel } = useCancel(place.id, () => {
    close(place);
  });
  const { result, error } = useSessionsRead(draft !== undefined && message !== null);
  if (cancelled !== null) {
    return (
      <p role="status" className="m-0">
        Dropped.
      </p>
    );
  }
  const targets = message === null ? undefined : targetsOf(message, result?.data.sessions);
  const nowhere = draft !== undefined && targets?.length === 0;
  const shown = draft !== undefined && (!nowhere || isTouched(draft, message)) ? draft : null;
  const wasSent = draft?.outcome?.kind === "sent";
  return (
    <div className="flex flex-col gap-3">
      {shown === null ? null : (
        <MessageForm
          place={place}
          label="Your message"
          asks={null}
          held={shown.sending ? null : heldWords(place, message, shown.picked, targets)}
        >
          {message !== null && targets === undefined ? (
            <p className="text-muted m-0 text-sm">
              {error === null ? "Reading the sessions…" : `The sessions could not be read: ${error.message}`}
            </p>
          ) : null}
          {targets === undefined || targets.length === 0 ? null : (
            <SessionPicker
              sessions={targets}
              picked={shown.picked}
              disabled={shown.sending}
              onPick={(session) => {
                pick(place, session);
              }}
            />
          )}
        </MessageForm>
      )}
      {nowhere && shown === null ? (
        <p role="status" className="text-warn-text m-0">
          {noSessionWords(place.member)}
        </p>
      ) : null}
      {message !== null && !wasSent && (draft === undefined || nowhere) ? (
        <div className="flex flex-wrap gap-3">
          {draft === undefined ? (
            <Button
              disabled={sending}
              onClick={() => {
                type(place, message.text, null);
              }}
            >
              Send it again…
            </Button>
          ) : null}
          <Button disabled={sending} onClick={cancel}>
            Drop it
          </Button>
        </div>
      ) : null}
      {message === null || failure === null ? null : (
        <p role="alert" className="m-0 wrap-anywhere">
          {failureWords(failure, MAY_BE_DROPPED)}
        </p>
      )}
    </div>
  );
}
