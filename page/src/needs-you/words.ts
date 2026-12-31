import { NeedsYouKind, NeedsYouPart, WaitingWorkKind } from "../data/constants";

/** The heading of each part, as in cli/render/needs_you.py: PART_WORDS. */
export const PART_WORDS: Record<NeedsYouPart, string> = {
  [NeedsYouPart.Decide]: "You decide",
  [NeedsYouPart.Release]: "Ready to release",
  [NeedsYouPart.ByHand]: "Only you can do",
  [NeedsYouPart.NoQuestion]: "Waiting, with nothing asked",
};

/** The words of each kind, as in cli/render/needs_you.py: KIND_WORDS. */
export const KIND_WORDS: Record<NeedsYouKind, string> = {
  [NeedsYouKind.Case]: "question",
  [NeedsYouKind.Question]: "question",
  [NeedsYouKind.Session]: "session waiting",
  [NeedsYouKind.UndeliveredMessage]: "your message was not answered",
  [NeedsYouKind.RefusedResume]: "answer refused",
  [NeedsYouKind.PausedRun]: "paused run",
};

/** What a machine has still to do, as in cli/render/needs_you.py: WORK_WORDS. */
export const WORK_WORDS: Record<WaitingWorkKind, string> = {
  [WaitingWorkKind.Answer]: "your answer is not handed back yet",
  [WaitingWorkKind.Question]: "its answering stopped part-way",
};

/** The counts of the measure, as in cli/render/needs_you.py: _measure_line. */
export const MEASURE_WORDS = {
  reached: "reached you",
  took_recommendation: "answered as recommended",
  settled: "settled without you",
} as const;

export const NO_MEMBER = "no member";
export const NO_MACHINE = "its machine was removed";
export const NO_AGE = "time not recorded";
export const NO_STOP_REASON = "stop reason not recorded";
export const NO_SESSION_LINE = "it did not say for what";
