import { z } from "zod";

/**
 * What the hub gives for one route: a status and a body, or a dropped connection.
 * `fixtures/*.json` hold one of each route's, and the fixture server plays them back.
 */
const routeSchema = z.union([
  z.object({ drop: z.literal(true) }),
  z.object({ status: z.number().int(), body: z.unknown() }),
]);

/** The reply for each id that a call's document names, and the one for any other id. */
const byIdSchema = z.object({ byId: z.record(z.string(), routeSchema), other: routeSchema });

/** A write for a question: the reply for each run id, for each case's number, and the one for any other. */
const writeSchema = z.object({
  byRun: z.record(z.string(), routeSchema),
  byCase: z.record(z.string(), routeSchema),
  other: routeSchema,
});

const memberSchema = z.object({ id: z.string(), name: z.string() }).nullable();

/** The keys of a line that the fixture server works with; the rest is passed on. */
const lineSchema = z.looseObject({
  event: z.string(),
  kind: z.string(),
  id: z.string(),
  at: z.string(),
  member: memberSchema,
  to: memberSchema,
  programs: z.array(z.string()),
  machine: z.string().nullable(),
});

/** What the hub works `activity` out from: every line, newest first, and records by `<kind>:<id>`. */
const activitySchema = z.object({
  /** The number of the last answer marked read. */
  marker: z.number().int(),
  /** The `decision_no` of the last case marked read. */
  cases_marker: z.number().int(),
  notice: z.string().nullable(),
  lines: z.array(lineSchema),
  records: z.record(z.string(), z.object({ notice: z.string().nullable(), record: z.unknown() })),
});

export const fixtureSchema = z.object({
  /** What the hub's clock says, stamped on every read as `Amoeba-Hub-Time`. */
  hub_time: z.iso.datetime({ offset: true }),
  signIn: routeSchema,
  machines: routeSchema,
  sessions: routeSchema,
  /** `session`: the reply for each session id, and the one for any other id. */
  session: byIdSchema,
  needsYou: routeSchema,
  answer: writeSchema,
  dismiss: writeSchema,
  /** By the mandate's number. */
  carryStop: byIdSchema,
  /** By session id. */
  writeToSession: byIdSchema,
  /** By message id. */
  cancelMessage: byIdSchema,
  /** By session id. */
  giveMandate: byIdSchema,
  programs: routeSchema,
  /** `list programs` with `all`, and the other lists of how Amoeba is set up. */
  allPrograms: routeSchema,
  members: routeSchema,
  standing: routeSchema,
  rules: routeSchema,
  mandates: routeSchema,
  activity: z.union([activitySchema, routeSchema]),
  markRead: routeSchema,
});

export type Fixture = z.output<typeof fixtureSchema>;
export type ActivityFixture = z.output<typeof activitySchema>;
export type FixtureRoute = z.output<typeof routeSchema>;
