import type { z } from "zod";

import type { ReadThrough } from "./activity-list";
import {
  ANSWER_OPERATION,
  AnswerOutcome,
  CALL_PATH_PREFIX,
  DISMISS_OPERATION,
  DismissOutcome,
  MARK_READ_OPERATION,
  MarkReadOutcome,
  RefusalCode,
  ResumeOutcome,
} from "./constants";
import { post } from "./post";
import { answerRecordedSchema, dismissResultSchema, markReadResultSchema } from "./write-schemas";

/** The question a write is for. The hub takes no write that does not name its pause. */
export interface Pause {
  runId: string;
  pausedAt: string;
}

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
  | { kind: "dismissed"; before: boolean }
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
function documentFor({ runId, pausedAt }: Pause, text: Record<string, string>): Record<string, string> {
  return { run_id: runId, paused_at: pausedAt, ...text };
}

/** `answer`: record the user's answer. Never rejects, and never sends twice. */
export async function sendAnswer(pause: Pause, text: string): Promise<WriteOutcome> {
  const reply = await write(ANSWER_OPERATION, documentFor(pause, { text }), answerRecordedSchema);
  if ("kind" in reply) return reply;
  const { result } = reply.result;
  if (result.outcome === AnswerOutcome.Rejected) return { kind: "not_taken", message: result.problems.join(" ") };
  const { resume, waiting_on_machine: waiting } = result;
  return {
    kind: "recorded",
    number: result.answer_seq,
    waitsFor: waiting === null ? null : { machine: waiting.machine, lastCalledAt: waiting.last_called_at },
    undelivered:
      resume === null || resume.outcome === ResumeOutcome.Resumed ? null : (resume.detail ?? resume.outcome),
    hubTime: reply.hubTime,
  };
}

/** `dismiss`: close the question with a reason. Never rejects, and never sends twice. */
export async function sendDismissal(pause: Pause, reason: string): Promise<WriteOutcome> {
  const reply = await write(DISMISS_OPERATION, documentFor(pause, { reason }), dismissResultSchema);
  if ("kind" in reply) return reply;
  const { result } = reply;
  if (result.outcome === DismissOutcome.Rejected) return { kind: "not_taken", message: result.problems.join(" ") };
  return { kind: "dismissed", before: result.outcome === DismissOutcome.Unchanged };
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
