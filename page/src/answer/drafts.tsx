import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";

import { NeedsYouKind, type NeedsYouPart, type Stalls, type Writing } from "../data/constants";
import type { NeedsYouMandate } from "../data/needs-you-schemas";
import type { Subject, WriteOutcome } from "../data/writes";

/** A question a form answers, with what is shown of it once no read holds it any more. */
export interface AskedQuestion {
  subject: Subject;
  kind: typeof NeedsYouKind.Question | typeof NeedsYouKind.RefusedResume | typeof NeedsYouKind.Case;
  /** Where its entry stood, which places its row when no read holds it. */
  part: NeedsYouPart;
  stalls: Stalls;
  since: Date | null;
  text: string | null;
  /** What only a case has; null for a run's question. */
  held: {
    /** What Amoeba recommends, when one press can take it. */
    recommendation: string | null;
    /** Whether the session that asked would be told of an answer now. */
    writing: Writing;
    /** The mandate that waits for the case, which is stopped where another case is dismissed. */
    mandate: Pick<NeedsYouMandate, "mandate" | "initiative"> | null;
  } | null;
}

/** What the user has typed for one question, and what came of sending it. */
export interface Draft {
  question: AskedQuestion;
  answer: string;
  /** Whether the reason for a dismissal is asked for, or whether to stop carrying on. */
  dismissing: boolean;
  reason: string;
  sending: boolean;
  /** Since when the question had waited when it was last sent: which refusal, of a refused resume. */
  sentSince: Date | null;
  outcome: WriteOutcome | null;
}

type DraftChanges = Partial<Omit<Draft, "question">>;

interface Drafts {
  drafts: ReadonlyMap<string, Draft>;
  change: (question: AskedQuestion, changes: DraftChanges) => void;
  /** Forget the question's text and outcome. */
  close: (question: AskedQuestion) => void;
}

/** What tells one question from another: its run and its pause, or its case. */
export function questionKey({ subject }: Pick<AskedQuestion, "subject">): string {
  return subject.kind === "case" ? `case:${subject.number}` : JSON.stringify([subject.runId, subject.pausedAt]);
}

/** What a question is called: its run, or its case. */
export function nameOf(subject: Subject): string {
  return subject.kind === "case" ? `case ${subject.number}` : subject.runId;
}

export function blankDraft(question: AskedQuestion): Draft {
  return { question, answer: "", dismissing: false, reason: "", sending: false, sentSince: null, outcome: null };
}

const SETTLED: ReadonlySet<WriteOutcome["kind"]> = new Set(["recorded", "case_answered", "dismissed", "stopped"]);

/** Whether the write is over: there is nothing left to send. */
export function isSettled({ outcome }: Pick<Draft, "outcome">): boolean {
  return outcome !== null && SETTLED.has(outcome.kind);
}

/**
 * Whether the run has refused to resume since the write was over, for the first time or once more.
 * Just after it was sent, the last read still holds what it answers, which waited since `sentSince`.
 */
export function isRefusedSince(draft: Draft, { kind, since }: AskedQuestion): boolean {
  return (
    isSettled(draft) &&
    kind === NeedsYouKind.RefusedResume &&
    since !== null &&
    since.getTime() !== draft.sentSince?.getTime()
  );
}

/** Whether there is something to lose: text, or an outcome that has not been closed. */
export function isKept({ answer, reason, sending, outcome }: Draft): boolean {
  return answer.trim() !== "" || reason.trim() !== "" || sending || outcome !== null;
}

const DraftsContext = createContext<Drafts | null>(null);

/**
 * Holds every draft of the page in memory, above what the address shows, so neither a new
 * read nor another part of the page loses one. A reload does.
 */
export function DraftsProvider({ children }: { children: ReactNode }): React.JSX.Element {
  const [drafts, setDrafts] = useState<ReadonlyMap<string, Draft>>(() => new Map());
  const change = useCallback((question: AskedQuestion, changes: DraftChanges) => {
    const key = questionKey(question);
    setDrafts((held) => new Map(held).set(key, { ...(held.get(key) ?? blankDraft(question)), question, ...changes }));
  }, []);
  const close = useCallback((question: AskedQuestion) => {
    setDrafts((held) => new Map([...held].filter(([key]) => key !== questionKey(question))));
  }, []);
  const value = useMemo(() => ({ drafts, change, close }), [drafts, change, close]);
  return <DraftsContext value={value}>{children}</DraftsContext>;
}

/** @throws {Error} outside a {@link DraftsProvider}. */
export function useDrafts(): Drafts {
  const drafts = useContext(DraftsContext);
  if (drafts === null) throw new Error("no DraftsProvider is above this component");
  return drafts;
}
