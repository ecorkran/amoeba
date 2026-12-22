import { z } from "zod";

/** A time the hub wrote: ISO-8601 with an offset, kept as a `Date`. */
const hubTimestamp = z.iso.datetime({ offset: true }).transform((text) => new Date(text));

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
export type MachinesView = z.output<typeof machinesViewSchema>;
export type SessionRow = z.output<typeof sessionRowSchema>;
export type SessionsView = z.output<typeof sessionsViewSchema>;
