import type { ActivityLineView } from "../data/activity-schemas";
import type { Case } from "../data/case-schemas";
import { ActivityEvent, CaseClosedReason, CaseNeeds, CaseReason, CaseState, Door } from "../data/constants";
import { EVENTS, plainWords } from "./events";

/** What a case is, as in cli/render/case.py: STATE_WORDS. */
export const STATE_WORDS: Record<CaseState, string> = {
  [CaseState.Judging]: "being judged",
  [CaseState.Settled]: "settled",
  [CaseState.ForPm]: "for you",
  [CaseState.Closed]: "closed",
};

/** Why a case is the PM's, as in cli/render/case.py: REASON_WORDS. */
export const REASON_WORDS: Record<CaseReason, string> = {
  [CaseReason.LeftToPm]: "Amoeba left it to you",
  [CaseReason.Declined]: "the agent did not act on the decision",
  [CaseReason.ModelFailed]: "the model call failed",
  [CaseReason.NoReply]: "no judgement came back",
  [CaseReason.TurnLimit]: "the turn was sent back as often as it may be",
  [CaseReason.OtherHook]: "another hook sent the turn back",
  [CaseReason.MemberUnknown]: "cf failed, so its member is not known",
  [CaseReason.DecisionsStopped]: "decisions are switched off",
  [CaseReason.NoGrant]: "it orders something that no words of yours allow",
  [CaseReason.Unclear]: "the check could not tell what the decision orders",
  [CaseReason.CheckFailed]: "the check of the decision failed",
  [CaseReason.MandateHeld]: "carrying on has stopped",
  [CaseReason.MandateEnded]: "carrying on has ended",
};

/** What a question that the judge left to the PM needs of them. */
export const NEEDS_WORDS: Record<CaseNeeds, string> = {
  [CaseNeeds.Decision]: "a decision",
  [CaseNeeds.Release]: "a yes to a release that is ready",
  [CaseNeeds.ByHand]: "something only you can do",
  [CaseNeeds.Nothing]: "nothing",
};

/** How a case closed, as in cli/render/case.py: CLOSED_WORDS. */
export const CLOSED_WORDS: Record<CaseClosedReason, string> = {
  [CaseClosedReason.HeWrote]: "you wrote in that session",
  [CaseClosedReason.Aged]: "it waited too long",
  [CaseClosedReason.Answered]: "it was answered",
  [CaseClosedReason.Dismissed]: "it was dismissed",
  [CaseClosedReason.MovedOn]: "what it asked about is over",
};

/** What an answer that is not the PM's recorded words is called, as in cli/render/case.py: ANSWERED_WORDS. */
const ANSWERED_WORDS: Partial<Record<Door, string>> = {
  [Door.Cli]: "answered from a terminal",
  [Door.Mcp]: "answered over MCP",
};

/** What the words that closed a case are: the PM's own only with a record (324 D5). */
export function closingLabel({ reason, said, via }: Pick<NonNullable<Case["closed"]>, "reason" | "said" | "via">): string {
  if (said !== null) return "What closed it";
  const answered = reason === CaseClosedReason.Answered && via !== null ? ANSWERED_WORDS[via] : undefined;
  return answered ?? "The reason given";
}

/** The reasons of a case that is not shown as not judged (store/case_values.py: all but NOT_JUDGED_REASONS). */
const JUDGED_REASONS: readonly string[] = [
  CaseReason.LeftToPm,
  CaseReason.Declined,
  CaseReason.NoGrant,
  CaseReason.Unclear,
  CaseReason.MandateHeld,
  CaseReason.MandateEnded,
];

/** The reasons of a decision that was not given to the agent (store/case_values.py: WITHHELD_REASONS). */
const WITHHELD_REASONS: readonly string[] = [CaseReason.NoGrant, CaseReason.Unclear, CaseReason.CheckFailed];

/** What the judge's text is: its decision, what it recommends when that was withheld, or why it left the case. */
export function decisionLabel({ reason, decision_no }: { reason: string | null; decision_no: number | null }): string {
  if (reason !== null && WITHHELD_REASONS.includes(reason)) return "Amoeba recommends";
  return decision_no === null ? "Why it was left" : "Decided";
}

/** Whether Amoeba opened the case itself, about carrying on: no agent asked anything (store/case_values.py:
 * MANDATE_REASONS). */
export function isOfMandate(reason: string | null): boolean {
  return reason === CaseReason.MandateHeld || reason === CaseReason.MandateEnded;
}

/** What the detail of a case says. */
export function detailLabel(reason: string | null): string {
  if (reason === CaseReason.Declined) return "Why it was declined";
  if (isOfMandate(reason)) return "What stopped it";
  return reason === CaseReason.NoGrant || reason === CaseReason.Unclear ? "Why it was withheld" : "What failed";
}

/** An opened case that is settled, said as the decision it is (cli/render/activity.py: DECIDED_WORDS). */
export const DECIDED_WORDS = "Amoeba decided";

/** The words of a value the hub sent; one this page does not know shows as it is. */
function wordsOf(words: Readonly<Record<string, string>>, value: string): string {
  return words[value] ?? plainWords(value);
}

/** Why a case is the PM's, and that it was not judged if so. */
export function reasonWords(reason: string): string {
  const words = wordsOf(REASON_WORDS, reason);
  return JUDGED_REASONS.includes(reason) ? words : `not judged: ${words}`;
}

/** What a line says happened. */
export function lineWords({ event, state }: Pick<ActivityLineView, "event" | "state">): string {
  if (event === ActivityEvent.CaseOpened && state === CaseState.Settled) return DECIDED_WORDS;
  return EVENTS[event].words;
}

/** The state of a case's line and why: its closing line says how it closed. */
export function caseStateWords(event: ActivityEvent, state: string, detail: string | null): string {
  const words = wordsOf(STATE_WORDS, state);
  if (detail === null) return words;
  const why = event === ActivityEvent.CaseClosed ? wordsOf(CLOSED_WORDS, detail) : reasonWords(detail);
  return `${words} (${why})`;
}
