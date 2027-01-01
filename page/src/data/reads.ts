import type { z } from "zod";

import {
  activityPageSchema,
  activityRecordSchema,
  type ActivityPage,
  type ActivityRecordView,
} from "./activity-schemas";
import {
  ACTIVITY_OPERATION,
  ActivityOutcome,
  CALL_PATH_PREFIX,
  LIST_OPERATION,
  ListSubject,
  NEEDS_YOU_OPERATION,
  RefusalCode,
  SESSION_OPERATION,
} from "./constants";
import {
  membersViewSchema,
  rulesViewSchema,
  standingViewSchema,
  type MembersView,
  type RulesView,
  type StandingView,
} from "./known-schemas";
import { mandatesViewSchema, type MandatesView } from "./mandate-schemas";
import { menusOf, type Menus } from "./menus";
import { needsYouViewSchema, type NeedsYouView } from "./needs-you-schemas";
import { post, type PostOutcome } from "./post";
import { machinesViewSchema, programsViewSchema, sessionsViewSchema, type ProgramsView } from "./schemas";
import { sessionViewSchema, type SessionView } from "./session-schemas";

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

/** The latest of one read: data, and the error of a read after it. */
export interface ReadState<T> {
  result: ReadResult<T> | undefined;
  error: ReadError | null;
}

export function isSignedOut(failure: ReadFailure | undefined): boolean {
  return failure?.kind === "refused" && failure.code === RefusalCode.SignedOut;
}

function hubError(message: string): ReadError {
  return new ReadError({ kind: "refused", code: RefusalCode.HubError, message });
}

/** A reply that fails its schema is shown as the hub's error. */
function parseResult<S extends z.ZodType>(
  /** What was asked for, as an error names it. */
  what: string,
  schema: S,
  outcome: Extract<PostOutcome, { kind: "done" }>,
): ReadResult<z.output<S>> {
  const parsed = schema.safeParse(outcome.result);
  if (!parsed.success) {
    const issue = parsed.error.issues[0];
    const where = issue === undefined ? "" : ` (${issue.path.join(".")}: ${issue.message})`;
    throw hubError(`the hub's ${what} was not what this page expects${where}`);
  }
  if (outcome.hubTime === null) {
    throw hubError(`the hub's ${what} did not say what time it is`);
  }
  return { data: parsed.data, hubTime: outcome.hubTime, receivedAt: Date.now() };
}

/** Post one document to an operation and read its result. @throws {ReadError} */
async function read<S extends z.ZodType>(
  operation: string,
  document: Record<string, unknown>,
  { what, schema }: { what: string; schema: S },
): Promise<ReadResult<z.output<S>>> {
  const outcome = await post(CALL_PATH_PREFIX + operation, { document });
  if (outcome.kind === "done") return parseResult(what, schema, outcome);
  throw new ReadError(outcome);
}

function readList<S extends z.ZodType>(
  subject: ListSubject,
  schema: S,
  more: Record<string, unknown> = {},
): Promise<ReadResult<z.output<S>>> {
  return read(LIST_OPERATION, { subject, ...more }, { what: `list of ${subject}`, schema });
}

/** `list machines`. @throws {ReadError} */
export function readMachines(): Promise<ReadResult<z.output<typeof machinesViewSchema>>> {
  return readList(ListSubject.Machines, machinesViewSchema);
}

/** `list sessions`. @throws {ReadError} */
export function readSessions(): Promise<ReadResult<z.output<typeof sessionsViewSchema>>> {
  return readList(ListSubject.Sessions, sessionsViewSchema);
}

/** `list programs` and `list machines` as the activity's menus. @throws {ReadError} */
export async function readMenus(): Promise<ReadResult<Menus>> {
  const [programs, machines] = await Promise.all([
    readList(ListSubject.Programs, programsViewSchema),
    readMachines(),
  ]);
  return { ...programs, data: menusOf(programs.data, machines.data) };
}

/** `list programs` with those that have no members. @throws {ReadError} */
export function readAllPrograms(): Promise<ReadResult<ProgramsView>> {
  return readList(ListSubject.Programs, programsViewSchema, { all: true });
}

/** `list members`. @throws {ReadError} */
export function readMembers(): Promise<ReadResult<MembersView>> {
  return readList(ListSubject.Members, membersViewSchema);
}

/** `list standing`: the active standing answers. @throws {ReadError} */
export function readStanding(): Promise<ReadResult<StandingView>> {
  return readList(ListSubject.Standing, standingViewSchema);
}

/** `list rules`: the rules files in each checkout. @throws {ReadError} */
export function readRules(): Promise<ReadResult<RulesView>> {
  return readList(ListSubject.Rules, rulesViewSchema);
}

/** `list mandates`: what sessions carry on with. @throws {ReadError} */
export function readMandates(): Promise<ReadResult<MandatesView>> {
  return readList(ListSubject.Mandates, mandatesViewSchema);
}

/** `needs_you`: everything that waits on the PM. @throws {ReadError} */
export function readNeedsYou(): Promise<ReadResult<NeedsYouView>> {
  return read(NEEDS_YOU_OPERATION, {}, { what: "list of what needs you", schema: needsYouViewSchema });
}

/**
 * `activity`: a page of what happened, that `document` narrows, from `before` on or from the
 * newest line. A page after the first that the hub rejects is a failed read, so the pages
 * before it stay. @throws {ReadError}
 */
export async function readActivity(
  document: Record<string, unknown>,
  before: string | null,
): Promise<ReadResult<ActivityPage>> {
  const asked = before === null ? document : { ...document, before };
  const page = await read(ACTIVITY_OPERATION, asked, { what: "list of what happened", schema: activityPageSchema });
  if (before !== null && page.data.outcome === ActivityOutcome.Rejected) {
    throw hubError(page.data.problems.join(" "));
  }
  return page;
}

/** `activity` with `record`: one record in full, by its `<kind>:<id>`. @throws {ReadError} */
export function readActivityRecord(record: string): Promise<ReadResult<ActivityRecordView>> {
  return read(ACTIVITY_OPERATION, { record }, { what: "record", schema: activityRecordSchema });
}

/** `session`: one session's own page. @throws {ReadError} */
export function readSession(sessionId: string): Promise<ReadResult<SessionView>> {
  return read(SESSION_OPERATION, { session: sessionId }, { what: "page of a session", schema: sessionViewSchema });
}
