import type { z } from "zod";

import type { ReadThrough } from "./activity-list";
import {
  ANSWER_OPERATION,
  AnswerOutcome,
  CALL_PATH_PREFIX,
  CARRY_STOP_OPERATION,
  CarryStopOutcome,
  DISMISS_OPERATION,
  DismissOutcome,
  MARK_READ_OPERATION,
  MarkReadOutcome,
  RefusalCode,
  ResumeOutcome,
  type Writing,
} from "./constants";
import { post } from "./post";
import { answerRecordedSchema, carryStopResultSchema, dismissResultSchema, markReadResultSchema } from "./write-schemas";

/**
 * What a write is for: a run's pause, or a question that an agent left at the end of its turn.
 * The hub takes no write that names neither.
 */
export type Subject = { kind: "pause"; runId: string; pausedAt: string } | { kind: "case"; number: number };

/** What the user answers: their own text, or, for a case, that Amoeba's recommendation is done. */
export type Answer = { text: string } | { recommended: true };

/** What a write came to. The first two are the end of it; after the others the text may be sent again. */
export type WriteOutcome =
  | {
      kind: "recorded";
      /** The number `amoeba retract` takes. */
      number: number;
      /** The machine that hands it to the run at its next call. */
      waitsFor: { machine: string; lastCalledAt: Date | null } | null;
      /** Why it cannot be handed over at all. */
      undelivered: string | null;
      hubTime: Date;
    }
  | {
      kind: "case_answered";
      /** The number of the record of the user's words. */
      said: number;
      /** Whether the session that asked is told, and when it sees it. */
      writing: Writing;
      /** Whether the question still waits: words to a held mandate are read before it goes on. */
      staysOpen: boolean;
    }
  | { kind: "dismissed"; before: boolean; subject: Subject["kind"] }
  /** A mandate was ended, now or `before`; `run` was under way and goes on by itself. */
  | { kind: "stopped"; before: boolean; run: string | null }
  | WriteFailure;

/** Why a write is not known to be done; it may be sent again. */
export type WriteFailure =
  /** The hub did not take it, so nothing was written. */
  | { kind: "not_taken"; message: string }
  | { kind: "signed_out" }
  /** No usable reply came back, so it may have been written. */
  | { kind: "unknown"; reason: string };

const UNEXPECTED: WriteFailure = { kind: "unknown", reason: "the hub's reply was not what this page expects" };

interface Reply<T> {
  result: T;
  hubTime: Date;
}

/** Post one write, once, and read its reply with `schema`; or what else came of it. */
export async function write<S extends z.ZodType>(
  operation: string,
  document: Record<string, unknown>,
  schema: S,
): Promise<Reply<z.output<S>> | WriteFailure> {
  const outcome = await post(CALL_PATH_PREFIX + operation, { document });
  switch (outcome.kind) {
    case "no_answer":
      return { kind: "unknown", reason: outcome.reason };
    case "refused":
      if (outcome.code === RefusalCode.SignedOut) return { kind: "signed_out" };
      return { kind: "not_taken", message: outcome.message };
    case "done": {
      const parsed = schema.safeParse(outcome.result);
      if (!parsed.success || outcome.hubTime === null) return UNEXPECTED;
      return { result: parsed.data, hubTime: outcome.hubTime };
    }
  }
}

/** The document of a write for one question. */
function documentFor(subject: Subject, given: Record<string, unknown>): Record<string, unknown> {
  if (subject.kind === "case") return { case: subject.number, ...given };
  return { run_id: subject.runId, paused_at: subject.pausedAt, ...given };
}

/** `answer`: record the user's answer. Never rejects, and never sends twice. */
export async function sendAnswer(subject: Subject, answer: Answer): Promise<WriteOutcome> {
  const reply = await write(ANSWER_OPERATION, documentFor(subject, answer), answerRecordedSchema);
  if ("kind" in reply) return reply;
  const { result } = reply.result;
  if (result.outcome === AnswerOutcome.Rejected) return { kind: "not_taken", message: result.problems.join(" ") };
  if (result.case !== null) {
    const { said, writing, stays_open: staysOpen } = result.case;
    return { kind: "case_answered", said, writing, staysOpen };
  }
  const { resume, waiting_on_machine: waiting } = result;
  if (result.answer_seq === null) return UNEXPECTED;
  return {
    kind: "recorded",
    number: result.answer_seq,
    waitsFor: waiting === null ? null : { machine: waiting.machine, lastCalledAt: waiting.last_called_at },
    undelivered:
      resume === null || resume.outcome === ResumeOutcome.Resumed ? null : (resume.detail ?? resume.outcome),
    hubTime: reply.hubTime,
  };
}

/** `dismiss`: close the question; only a case may have a blank reason. Never rejects, and never sends twice. */
export async function sendDismissal(subject: Subject, reason: string): Promise<WriteOutcome> {
  const given = subject.kind === "case" && reason.trim() === "" ? {} : { reason };
  const reply = await write(DISMISS_OPERATION, documentFor(subject, given), dismissResultSchema);
  if ("kind" in reply) return reply;
  const { result } = reply;
  if (result.outcome === DismissOutcome.Rejected) return { kind: "not_taken", message: result.problems.join(" ") };
  return { kind: "dismissed", before: result.outcome === DismissOutcome.Unchanged, subject: subject.kind };
}

/** `carry_stop`: end the mandate with this number. Never rejects, and never sends twice. */
export async function sendCarryStop(mandate: number): Promise<WriteOutcome> {
  const reply = await write(CARRY_STOP_OPERATION, { mandate }, carryStopResultSchema);
  if ("kind" in reply) return reply;
  const { result } = reply;
  if (result.outcome === CarryStopOutcome.Rejected) return { kind: "not_taken", message: result.problems.join(" ") };
  return { kind: "stopped", before: result.outcome === CarryStopOutcome.Unchanged, run: result.run };
}

/**
 * `mark_read`: mark every answer and every case up to the numbers there are read, in one
 * call; `null` when that is done, now or before. Never rejects, and never sends twice.
 */
export async function sendMarkRead({ answers, cases }: ReadThrough): Promise<WriteFailure | null> {
  const document = {
    ...(answers !== null && { through: answers }),
    ...(cases !== null && { cases_through: cases }),
  };
  const reply = await write(MARK_READ_OPERATION, document, markReadResultSchema);
  if ("kind" in reply) return reply;
  const { result } = reply;
  return result.outcome === MarkReadOutcome.Rejected ? { kind: "not_taken", message: result.problems.join(" ") } : null;
}
