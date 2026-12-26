import { z } from "zod";

/**
 * What the hub gives for one route: a status and a body, or a dropped connection.
 * `fixtures/*.json` hold one of each route's, and the fixture server plays them back.
 */
const routeSchema = z.union([
  z.object({ drop: z.literal(true) }),
  z.object({ status: z.number().int(), body: z.unknown() }),
]);

/** A write: the reply for each run id, and the one for any other. */
const writeSchema = z.object({ byRun: z.record(z.string(), routeSchema), other: routeSchema });

export const fixtureSchema = z.object({
  /** What the hub's clock says, stamped on every read as `Amoeba-Hub-Time`. */
  hub_time: z.iso.datetime({ offset: true }),
  signIn: routeSchema,
  machines: routeSchema,
  sessions: routeSchema,
  /** `session`: the reply for each session id, and the one for any other id. */
  session: z.object({ byId: z.record(z.string(), routeSchema), other: routeSchema }),
  needsYou: routeSchema,
  answer: writeSchema,
  dismiss: writeSchema,
});

export type Fixture = z.output<typeof fixtureSchema>;
export type FixtureRoute = z.output<typeof routeSchema>;
