import { z } from "zod";

import { ReportSource, SessionState, StandingReach } from "./constants";

/** A time the hub wrote: ISO-8601 with an offset, kept as a `Date`. */
export const hubTimestamp = z.iso.datetime({ offset: true }).transform((text) => new Date(text));

/** `operations/decisions_models.py: MemberName`. */
export const memberNameSchema = z.object({ id: z.string(), name: z.string() });

/** `operations/list_registry.py: MachineLine`. */
export const machineLineSchema = z.object({
  name: z.string(),
  last_called_at: hubTimestamp.nullable(),
  client_version: z.string().nullable(),
  door_version: z.number().int().nullable(),
  behind: z.boolean().nullable(),
  calling: z.boolean(),
  local: z.boolean(),
});

/** `operations/list_registry.py: MachinesView`. */
export const machinesViewSchema = z.object({
  hub_door_version: z.number().int(),
  machines: z.array(machineLineSchema),
});

/** `operations/list_registry.py: ProgramRow`, the keys the page shows. */
const programRowSchema = z.object({
  program: z.string(),
  concept: z.object({ member: z.string(), path: z.string() }).nullable(),
  /** The ids of the active members. */
  members: z.array(z.string()),
  /** Names by id; the concept's member is here too, who may be no member. */
  names: z.record(z.string(), z.string()),
});

/** `operations/list_registry.py: ProgramsView`. */
export const programsViewSchema = z.object({ programs: z.array(programRowSchema) });

const everyStanding = {
  standing_id: z.number().int(),
  given_at: hubTimestamp,
  text: z.string(),
  withdrawn_at: hubTimestamp.nullable(),
  withdraw_reason: z.string().nullable(),
};

/** `operations/list_registry.py: StandingRow`: whom each reach names. */
export const standingRowSchema = z.discriminatedUnion("reach", [
  z.object({ reach: z.literal(StandingReach.All), ...everyStanding }),
  z.object({ reach: z.literal(StandingReach.Program), program: z.string(), ...everyStanding }),
  z.object({
    reach: z.literal(StandingReach.Member),
    member: z.string(),
    member_name: z.string(),
    ...everyStanding,
  }),
]);

/** `operations/session_report_view.py: ReportView`. */
export const reportViewSchema = z.object({
  state: z.enum(SessionState),
  line: z.string().nullable(),
  reported_at: hubTimestamp,
  source: z.enum(ReportSource),
  /** A `working` report past the hub's limit; the hub works it out. */
  silent: z.boolean(),
});

/** `operations/list_sessions.py: SessionRow`. */
export const sessionRowSchema = z.object({
  client: z.string(),
  directory: z.string(),
  started_at: hubTimestamp,
  heartbeat_at: hubTimestamp,
  push_confirmed_at: hubTimestamp.nullable(),
  machine: z.string(),
  client_version: z.string(),
  door_version: z.number().int(),
  behind: z.boolean(),
  report: reportViewSchema.nullable(),
  session_id: z.string(),
  member_id: z.string(),
  member_name: z.string(),
  programs: z.array(z.string()),
});

/** `operations/list_sessions.py: SessionsView`. */
export const sessionsViewSchema = z.object({
  hub_door_version: z.number().int(),
  sessions: z.array(sessionRowSchema),
});

/** `wire/protocol.py: DoneReply`, with the result still unread. */
const doneEnvelopeSchema = z.object({
  outcome: z.literal("done"),
  result: z.unknown(),
});

/** `wire/protocol.py: RefusedReply`. */
const refusedEnvelopeSchema = z.object({
  outcome: z.literal("refused"),
  code: z.string(),
  message: z.string(),
});

/** A reply is a done or a refused reply; anything else is no reply. */
export const replyEnvelopeSchema = z.discriminatedUnion("outcome", [
  doneEnvelopeSchema,
  refusedEnvelopeSchema,
]);

export type MachineLine = z.output<typeof machineLineSchema>;
export type MemberName = z.output<typeof memberNameSchema>;
export type ProgramsView = z.output<typeof programsViewSchema>;
export type MachinesView = z.output<typeof machinesViewSchema>;
export type ReportView = z.output<typeof reportViewSchema>;
export type SessionRow = z.output<typeof sessionRowSchema>;
export type SessionsView = z.output<typeof sessionsViewSchema>;
