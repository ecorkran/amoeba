import { useState, type ReactNode } from "react";

import type { UserMessage } from "../data/message-schemas";
import type { SessionRow } from "../data/schemas";
import { useSessionsRead } from "../data/use-reads";
import { useMessageDrafts, type MessageDraft, type ResendPlace } from "./message-drafts";
import { MessageForm } from "./MessageForm";
import { SessionPicker } from "./SessionPicker";

const NO_LONGER_WAITS =
  "This message no longer waits: it was sent again, dropped or answered. Your text stays here until you discard it.";
const PICKED_HAS_ENDED = "The session you picked can no longer be written to. Pick another.";

function noSessionWords(member: string): string {
  return `${member} has no running session that this can be sent to. Start one there to send it, or drop it.`;
}

type Targets = readonly SessionRow[] | undefined;

/** The sessions the message can go to, undefined until they are read, and why they were not. */
function useTargets(message: UserMessage | null): { targets: Targets; problem: string | null } {
  const [openedAt] = useState(() => Date.now());
  const { result, error } = useSessionsRead(message !== null);
  // What the board read before the form opened may name a session that has ended since.
  const read = result !== undefined && result.receivedAt >= openedAt ? result.data.sessions : undefined;
  const targets =
    message === null ? undefined : read?.filter((session) => session.member_id === message.member.id && !session.behind);
  return { targets, problem: error?.message ?? null };
}

/** Why the form cannot send now; null when it can, or when only a session is still to be picked. */
function heldWords(message: UserMessage | null, { place, picked, sending }: MessageDraft, targets: Targets): string | null {
  if (sending) return null;
  if (message === null) return NO_LONGER_WAITS;
  if (targets === undefined) return null;
  if (targets.length === 0) return noSessionWords(place.member);
  return picked === null || targets.some(({ session_id: id }) => id === picked) ? null : PICKED_HAS_ENDED;
}

/** Whether closing the form would lose more than the message's own text. */
function isTouched({ text, sending, outcome }: MessageDraft, message: UserMessage | null): boolean {
  return message === null || text !== message.text || sending || outcome !== null;
}

interface ResendFormProps {
  place: ResendPlace;
  draft: MessageDraft;
  /** The message as the last read has it; null once it is no longer undelivered. */
  message: UserMessage | null;
  /** What is left to do when there is no session to send it to. */
  otherwise: ReactNode;
}

/**
 * The open form that sends an undelivered message again: its text, and the running sessions of
 * its member, read while the form is open, of which the user picks one.
 */
export function ResendForm({ place, draft, message, otherwise }: ResendFormProps): React.JSX.Element {
  const { pick } = useMessageDrafts();
  const { targets, problem } = useTargets(message);
  const nowhere = targets?.length === 0 && draft.outcome?.kind !== "sent";
  if (nowhere && !isTouched(draft, message)) {
    return (
      <>
        <p role="status" className="text-warn-text m-0">
          {noSessionWords(place.member)}
        </p>
        {otherwise}
      </>
    );
  }
  return (
    <>
      <MessageForm place={place} label="Your message" asks={null} held={heldWords(message, draft, targets)}>
        {message !== null && targets === undefined ? (
          <p className="text-muted m-0 text-sm">
            {problem === null ? "Reading the sessions…" : `The sessions could not be read: ${problem}`}
          </p>
        ) : null}
        {targets === undefined || targets.length === 0 ? null : (
          <SessionPicker
            sessions={targets}
            picked={draft.picked}
            disabled={draft.sending}
            onPick={(session) => {
              pick(place, session);
            }}
          />
        )}
      </MessageForm>
      {nowhere ? otherwise : null}
    </>
  );
}
