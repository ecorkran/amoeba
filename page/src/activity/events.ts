import type { ActivityLineView } from "../data/activity-schemas";
import { ActivityEvent, ActivityKind, CaseClosedReason, DISMISSED } from "../data/constants";

/** Whose words a text is. */
export const Speaker = {
  Agent: "agent",
  Amoeba: "Amoeba",
  Pm: "PM",
  /** Of a case that was closed: a line has no door, and only words from the page are the PM's own (324 D5). */
  Answer: "answer",
  Reason: "reason",
} as const;
export type Speaker = (typeof Speaker)[keyof typeof Speaker];

/** What a line of an event says, and whose its texts are; `null` where it has none. */
interface EventLook {
  kind: ActivityKind;
  words: string;
  text: Speaker | null;
  /** Whose the text is that `text` answers or ends. */
  about: Speaker | null;
}

const { Agent, Amoeba, Pm } = Speaker;

/** Each event's kind and words, as in cli/render/activity.py: event_text. */
export const EVENTS: Record<ActivityEvent, EventLook> = {
  [ActivityEvent.RequestSent]: { kind: ActivityKind.Request, words: "request sent", text: Agent, about: null },
  [ActivityEvent.RequestEnded]: { kind: ActivityKind.Request, words: "request ended", text: Agent, about: Agent },
  [ActivityEvent.NoteSent]: { kind: ActivityKind.Note, words: "note sent", text: Agent, about: null },
  [ActivityEvent.QuestionAsked]: { kind: ActivityKind.Question, words: "question asked", text: Agent, about: null },
  [ActivityEvent.QuestionClosed]: { kind: ActivityKind.Question, words: "question closed", text: Amoeba, about: Agent },
  [ActivityEvent.AmoebaAnswered]: { kind: ActivityKind.AmoebaAnswer, words: "Amoeba answered", text: Amoeba, about: Agent },
  [ActivityEvent.PmAnswered]: { kind: ActivityKind.PmAnswer, words: "PM answered", text: Pm, about: Agent },
  [ActivityEvent.StandingGiven]: { kind: ActivityKind.Standing, words: "standing answer given", text: Pm, about: null },
  [ActivityEvent.ReleaseReported]: { kind: ActivityKind.Release, words: "release reported", text: Agent, about: null },
  [ActivityEvent.ReleaseVersioned]: { kind: ActivityKind.Release, words: "release versioned", text: Agent, about: null },
  [ActivityEvent.WakeStarted]: { kind: ActivityKind.Wake, words: "wake started", text: null, about: null },
  [ActivityEvent.SessionReported]: { kind: ActivityKind.Report, words: "session reported", text: Agent, about: null },
  [ActivityEvent.UserSaid]: { kind: ActivityKind.Said, words: "PM said", text: Pm, about: Agent },
  [ActivityEvent.MessageSent]: { kind: ActivityKind.Message, words: "message sent", text: Pm, about: Agent },
  [ActivityEvent.MessageEnded]: { kind: ActivityKind.Message, words: "message ended", text: Agent, about: Pm },
  [ActivityEvent.CaseOpened]: { kind: ActivityKind.Case, words: "case opened", text: Amoeba, about: Agent },
  [ActivityEvent.CaseClosed]: { kind: ActivityKind.Case, words: "case closed", text: Pm, about: Agent },
};

/** What closed a case that no message or typed words of the PM's did. */
const CASE_CLOSED_BY: Readonly<Record<string, Speaker>> = {
  [CaseClosedReason.Answered]: Speaker.Answer,
  [CaseClosedReason.Dismissed]: Speaker.Reason,
};

/** Whose a line's `text` is. A closed question's is the PM's only when they dismissed it. */
export function speakerOf(line: Pick<ActivityLineView, "event" | "detail">): Speaker | null {
  if (line.event === ActivityEvent.QuestionClosed && line.detail === DISMISSED) return Speaker.Pm;
  const closedBy = line.event === ActivityEvent.CaseClosed && line.detail !== null ? CASE_CLOSED_BY[line.detail] : undefined;
  return closedBy ?? EVENTS[line.event].text;
}

/** What a kind is called, in the menu and over a record. */
export const KIND_NAMES: Record<ActivityKind, string> = {
  [ActivityKind.Request]: "Request",
  [ActivityKind.Note]: "Note",
  [ActivityKind.Question]: "Question",
  [ActivityKind.AmoebaAnswer]: "Amoeba's answer",
  [ActivityKind.PmAnswer]: "PM's answer",
  [ActivityKind.Standing]: "Standing answer",
  [ActivityKind.Release]: "Release",
  [ActivityKind.Wake]: "Wake",
  [ActivityKind.Report]: "Session report",
  [ActivityKind.Said]: "PM's words",
  [ActivityKind.Message]: "Message to a session",
  [ActivityKind.Case]: "Case",
};

/** One of the hub's values as words: `waiting_on_pm` is "waiting on pm". */
export function plainWords(value: string): string {
  return value.replaceAll("_", " ");
}
