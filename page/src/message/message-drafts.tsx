import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";

import type { NeedsYouPart, Stalls } from "../data/constants";
import type { SendOutcome } from "../data/message-writes";
import { newKey } from "../data/new-key";

/** What a box writes: a message to a session, or an undelivered message sent again. */
export const Purpose = {
  Write: "write",
  Resend: "resend",
} as const;
export type Purpose = (typeof Purpose)[keyof typeof Purpose];

interface WritePlace {
  purpose: typeof Purpose.Write;
  /** The session's id. */
  id: string;
  /** The member, named for when no read holds it. */
  member: string;
}

export interface ResendPlace {
  purpose: typeof Purpose.Resend;
  /** The undelivered message's id. */
  id: string;
  member: string;
  /** Where its entry stood, which places its row when no read holds it. */
  part: NeedsYouPart;
  stalls: Stalls;
  since: Date | null;
}

/** What tells one draft from another, with the name of whom it is for. */
export type DraftPlace = WritePlace | ResendPlace;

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
  /** Of this text to this session: a second press of Send carries the same one. */
  key: string;
  /** The key of every text whose press got no reply, so the hub may hold its message. */
  unanswered: readonly string[];
  sending: boolean;
  outcome: SendOutcome | null;
}

type DraftChanges = Partial<Omit<MessageDraft, "place" | "key" | "picked">>;

interface MessageDrafts {
  drafts: ReadonlyMap<string, MessageDraft>;
  /** Take what is typed. `asks` is the session's line now, kept when the user begins to type. */
  type: (place: DraftPlace, text: string, asks: string | null) => void;
  /** Take the session a message is sent again to: to another one it is another message. */
  pick: (place: ResendPlace, session: string) => void;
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
    unanswered: [],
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

/**
 * Whether what stands in the box may be stored already. The hub looks for its key before any
 * other check, so the same press is safe then, also when nothing new could be sent.
 */
export function mayBeStored({ key, unanswered }: MessageDraft): boolean {
  return unanswered.includes(key);
}

/** The keys that are still without an answer once the press with `key` came to `came`. */
export function unansweredAfter(came: SendOutcome, { key, unanswered }: MessageDraft): readonly string[] {
  switch (came.kind) {
    case "unknown":
      return unanswered.includes(key) ? unanswered : [...unanswered, key];
    case "sent":
      return [];
    case "not_stored":
      return unanswered.filter((other) => other !== key);
    case "not_taken":
    case "signed_out":
      return unanswered;
  }
}

/** The undelivered messages whose form is open, or that were sent again and not closed. */
export function useResendPlaces(): readonly ResendPlace[] {
  return [...useMessageDrafts().drafts.values()].flatMap(({ place }) => (place.purpose === Purpose.Resend ? [place] : []));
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
  const pick = useCallback(
    (place: ResendPlace, session: string) => {
      const key = newKey();
      update(place, () => ({ picked: session, key }));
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
  const value = useMemo(() => ({ drafts, type, pick, change, close }), [drafts, type, pick, change, close]);
  return <DraftsContext value={value}>{children}</DraftsContext>;
}

/** @throws {Error} outside a {@link MessageDraftsProvider}. */
export function useMessageDrafts(): MessageDrafts {
  const drafts = useContext(DraftsContext);
  if (drafts === null) throw new Error("no MessageDraftsProvider is above this component");
  return drafts;
}
