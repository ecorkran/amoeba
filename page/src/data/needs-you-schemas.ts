import { z } from "zod";

import { NeedsYouKind, NeedsYouOutcome, NeedsYouPart, Stalls, WaitingWorkKind, Writing } from "./constants";
import { userMessageSchema } from "./message-schemas";
import { hubTimestamp, memberNameSchema } from "./schemas";

/** `operations/needs_you_models.py: NeedsYouRun`. What does not apply to the entry's kind is null. */
const needsYouRunSchema = z.object({
  run_id: z.string(),
  paused_at: z.string().nullable(),
  directory: z.string().nullable(),
  slice_label: z.string().nullable(),
  waiting_reason: z.string().nullable(),
  waiting_detail: z.string().nullable(),
  answer: z.string().nullable(),
  resume_detail: z.string().nullable(),
  pipeline: z.string().nullable(),
  checkpoint_kind: z.string().nullable(),
  problem: z.string().nullable(),
});

/** `operations/needs_you_models.py: NeedsYouSession`. */
const needsYouSessionSchema = z.object({
  session_id: z.string(),
  client: z.string(),
  directory: z.string(),
});

/** `operations/needs_you_models.py: NeedsYouMandate`: the initiative that a session carries on with. */
const needsYouMandateSchema = z.object({
  mandate: z.number().int(),
  initiative: z.number().int(),
  /** As of the last look at the plan; null before the first. */
  steps_left: z.number().int().nullable(),
});

/** `operations/needs_you_models.py: NeedsYouCase`. */
const needsYouCaseSchema = z.object({
  case: z.number().int(),
  reason: z.string(),
  not_judged: z.boolean(),
  why: z.string().nullable(),
  recommendation: z.string().nullable(),
  can_take: z.boolean(),
  /** Each look-up's name, whether it could be told, and its fact; never its answer. */
  looked_at: z.array(z.object({ name: z.string(), known: z.boolean(), fact: z.string() })),
  writing: z.enum(Writing),
  session: needsYouSessionSchema.nullable(),
  /** The mandate that goes on once the case is answered; null when none waits for it. */
  mandate: needsYouMandateSchema.nullable(),
});

/** What every entry holds, whatever its kind. */
const everyKind = {
  part: z.enum(NeedsYouPart),
  stalls: z.enum(Stalls),
  since: hubTimestamp.nullable(),
  member: memberNameSchema.nullable(),
  programs: z.array(z.string()),
  machine: z.string().nullable(),
  text: z.string().nullable(),
  commands: z.array(z.string()),
  /** The machine the commands must run on; null when any joined one will do. */
  run_on: z.string().nullable(),
};

/** The run of an entry that a sentence clears: its pause is always known. */
const askingRunSchema = needsYouRunSchema.extend({ paused_at: z.string() });

/** `operations/needs_you_models.py: NeedsYouEntry`. */
const needsYouEntrySchema = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal(NeedsYouKind.Case), case: needsYouCaseSchema, ...everyKind }),
  z.object({ kind: z.literal(NeedsYouKind.Question), run: askingRunSchema, ...everyKind }),
  z.object({ kind: z.literal(NeedsYouKind.Session), session: needsYouSessionSchema, ...everyKind }),
  z.object({ kind: z.literal(NeedsYouKind.UndeliveredMessage), message: userMessageSchema, ...everyKind }),
  z.object({ kind: z.literal(NeedsYouKind.RefusedResume), run: askingRunSchema, ...everyKind }),
  z.object({ kind: z.literal(NeedsYouKind.PausedRun), run: needsYouRunSchema, ...everyKind }),
]);

/** `operations/needs_you_models.py: WaitingWork`. */
const waitingWorkSchema = z.object({
  run_id: z.string(),
  paused_at: z.string(),
  member: memberNameSchema,
  kind: z.enum(WaitingWorkKind),
  since: hubTimestamp,
  commands: z.array(z.string()),
});

/** `operations/needs_you_models.py: NeedsYouMachine`. */
const needsYouMachineSchema = z.object({
  name: z.string(),
  last_called_at: hubTimestamp.nullable(),
  runs_reported_at: hubTimestamp.nullable(),
  runs_problem: z.string().nullable(),
  waiting_work: z.array(waitingWorkSchema),
});

/** `operations/needs_you_models.py: NeedsYouPeriod`: the cases that opened in 24 hours. */
const needsYouPeriodSchema = z.object({
  since: hubTimestamp,
  until: hubTimestamp,
  /** Became the user's, those that asked nothing left out. */
  reached: z.number().int(),
  /** Of these, answered on the page with "Do this". */
  took_recommendation: z.number().int(),
  /** Settled without the user, and still so. */
  settled: z.number().int(),
});

/** `operations/needs_you_models.py: NeedsYouResult`. */
export const needsYouViewSchema = z.discriminatedUnion("outcome", [
  z.object({
    outcome: z.literal(NeedsYouOutcome.Listed),
    notice: z.string().nullable(),
    /** By part, then by what they stall, then oldest first. */
    entries: z.array(needsYouEntrySchema),
    machines: z.array(needsYouMachineSchema),
    /** The newest first, ending when the hub was asked. */
    measure: z.array(needsYouPeriodSchema),
  }),
  z.object({ outcome: z.literal(NeedsYouOutcome.Rejected), problems: z.array(z.string()) }),
]);

export type NeedsYouView = z.output<typeof needsYouViewSchema>;
export type NeedsYouEntry = z.output<typeof needsYouEntrySchema>;
export type NeedsYouCase = z.output<typeof needsYouCaseSchema>;
export type NeedsYouMandate = z.output<typeof needsYouMandateSchema>;
export type NeedsYouSession = z.output<typeof needsYouSessionSchema>;
export type NeedsYouRun = z.output<typeof needsYouRunSchema>;
export type NeedsYouMachine = z.output<typeof needsYouMachineSchema>;
export type NeedsYouPeriod = z.output<typeof needsYouPeriodSchema>;
export type WaitingWork = z.output<typeof waitingWorkSchema>;
