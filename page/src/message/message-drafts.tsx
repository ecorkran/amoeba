import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";

import type { UserMessage } from "../data/message-schemas";
import { newKey } from "../data/new-key";
import type { WriteFailure } from "../data/writes";

/** What a box writes: a message to a session, or an undelivered message sent again. */
export const Purpose = {
  Write: "write",
  Resend: "resend",
} as const;
export type Purpose = (typeof Purpose)[keyof typeof Purpose];

/** What tells one draft from another, with the name of whom it is for. */
export interface DraftPlace {
  purpose: Purpose;
  /** The session's id, or the undelivered message's. */
  id: string;
  /** The member, named for when no read holds it. */
  member: string;
}

/** What the user has typed in one box, and what came of sending it. */
export interface MessageDraft {
  place: DraftPlace;
  text: string;
  /** The line the text answers, as it was when the user began to type; null for none. */
  question: string | null;
  /** The last line the user said this is not about, which is not offered again. */
  cleared: string | null;
  /** The session that a message is sent again to; null until one is picked. */
  picked: string | null;
  /** Of this text: a second press of Send carries the same one. */
  key: string;
  sending: boolean;
  outcome: { kind: "sent"; message: UserMessage } | WriteFailure | null;
}

type DraftChanges = Partial<Omit<MessageDraft, "place" | "key">>;

interface MessageDrafts {
  drafts: ReadonlyMap<string, MessageDraft>;
  /** Take what is typed. `asks` is the session's line now, kept when the user begins to type. */
  type: (place: DraftPlace, text: string, asks: string | null) => void;
  change: (place: DraftPlace, changes: DraftChanges) => void;
  /** Forget the text and what came of it. */
  close: (place: DraftPlace) => void;
}

export function blankDraft(place: DraftPlace): MessageDraft {
  return {
    place,
    text: "",
    question: null,
    cleared: null,
    picked: null,
    key: "",
    sending: false,
    outcome: null,
  };
}

/** The line a box shows as answered: the one kept, or before any typing the session's own. */
export function shownQuestion({ text, question, cleared }: MessageDraft, asks: string | null): string | null {
  if (text !== "") return question;
  return asks === cleared ? null : asks;
}

/** Whether there is something to lose: text, or a failure that says it may have been sent. */
export function isKept({ text, sending, outcome }: MessageDraft): boolean {
  return text !== "" || sending || (outcome !== null && outcome.kind !== "sent");
}

const DraftsContext = createContext<MessageDrafts | null>(null);

/** Holds every message that is not sent, in memory, above what the address shows, as 383's answers. */
export function MessageDraftsProvider({ children }: { children: ReactNode }): React.JSX.Element {
  const [drafts, setDrafts] = useState<ReadonlyMap<string, MessageDraft>>(() => new Map());
  const update = useCallback((place: DraftPlace, changesOf: (held: MessageDraft) => Partial<MessageDraft>) => {
    setDrafts((all) => {
      const held = all.get(place.id) ?? blankDraft(place);
      return new Map(all).set(place.id, { ...held, ...changesOf(held) });
    });
  }, []);
  const type = useCallback(
    (place: DraftPlace, text: string, asks: string | null) => {
      const key = newKey();
      update(place, (held) => ({
        text,
        key,
        question: shownQuestion(held, asks),
        // A failure stays beside the text it is about until the next press of Send.
        outcome: held.outcome?.kind === "sent" ? null : held.outcome,
      }));
    },
    [update],
  );
  const change = useCallback(
    (place: DraftPlace, changes: DraftChanges) => {
      update(place, () => changes);
    },
    [update],
  );
  const close = useCallback(({ id }: DraftPlace) => {
    setDrafts((all) => new Map([...all].filter(([key]) => key !== id)));
  }, []);
  const value = useMemo(() => ({ drafts, type, change, close }), [drafts, type, change, close]);
  return <DraftsContext value={value}>{children}</DraftsContext>;
}

/** @throws {Error} outside a {@link MessageDraftsProvider}. */
export function useMessageDrafts(): MessageDrafts {
  const drafts = useContext(DraftsContext);
  if (drafts === null) throw new Error("no MessageDraftsProvider is above this component");
  return drafts;
}
