import { NeedsYouKind, WaitingWorkKind } from "../data/constants";

/** The words of each kind, as in cli/render/needs_you.py: KIND_WORDS. */
export const KIND_WORDS: Record<NeedsYouKind, string> = {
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

export const NO_MEMBER = "no member";
export const NO_MACHINE = "its machine was removed";
export const NO_AGE = "time not recorded";
export const NO_STOP_REASON = "stop reason not recorded";
export const NO_SESSION_LINE = "it did not say for what";
