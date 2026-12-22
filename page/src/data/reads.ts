import type { z } from "zod";

import {
  CALL_PATH_PREFIX,
  LIST_OPERATION,
  ListSubject,
  RefusalCode,
} from "./constants";
import { post, type PostOutcome } from "./post";
import { machinesViewSchema, sessionsViewSchema } from "./schemas";

/** Why a read gave no data: the hub refused it, or did not answer. */
export type ReadFailure =
  | { kind: "refused"; code: string; message: string }
  | { kind: "no_answer"; reason: string };

/** A read that failed. TanStack Query keeps the last good data beside it. */
export class ReadError extends Error {
  readonly failure: ReadFailure;

  constructor(failure: ReadFailure) {
    super(failure.kind === "refused" ? failure.message : failure.reason);
    this.name = "ReadError";
    this.failure = failure;
  }
}

/** A good read: the data, the hub's time with it, and when the page received it. */
export interface ReadResult<T> {
  data: T;
  /** The hub's clock at the reply: every age is worked out from this. */
  hubTime: Date;
  /** The browser's `Date.now()` at the reply, for "read Ns ago" only. */
  receivedAt: number;
}

function hubError(message: string): ReadError {
  return new ReadError({ kind: "refused", code: RefusalCode.HubError, message });
}

/** A reply that fails its schema is shown as the hub's error. */
function parseResult<S extends z.ZodType>(
  subject: ListSubject,
  schema: S,
  outcome: Extract<PostOutcome, { kind: "done" }>,
): ReadResult<z.output<S>> {
  const parsed = schema.safeParse(outcome.result);
  if (!parsed.success) {
    const issue = parsed.error.issues[0];
    const where = issue === undefined ? "" : ` (${issue.path.join(".")}: ${issue.message})`;
    throw hubError(`the hub's list of ${subject} was not what this page expects${where}`);
  }
  if (outcome.hubTime === null) {
    throw hubError(`the hub's list of ${subject} did not say what time it is`);
  }
  return { data: parsed.data, hubTime: outcome.hubTime, receivedAt: Date.now() };
}

async function readList<S extends z.ZodType>(
  subject: ListSubject,
  schema: S,
): Promise<ReadResult<z.output<S>>> {
  const outcome = await post(CALL_PATH_PREFIX + LIST_OPERATION, {
    document: { subject },
  });
  if (outcome.kind === "done") return parseResult(subject, schema, outcome);
  throw new ReadError(outcome);
}

/** `list machines`. @throws {ReadError} */
export function readMachines(): Promise<ReadResult<z.output<typeof machinesViewSchema>>> {
  return readList(ListSubject.Machines, machinesViewSchema);
}

/** `list sessions`. @throws {ReadError} */
export function readSessions(): Promise<ReadResult<z.output<typeof sessionsViewSchema>>> {
  return readList(ListSubject.Sessions, sessionsViewSchema);
}
