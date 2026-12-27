import { z } from "zod";

import { NeedsYouKind, NeedsYouOutcome, WaitingWorkKind } from "./constants";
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

/** What every entry holds, whatever its kind. */
const everyKind = {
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

/** `operations/needs_you_models.py: NeedsYouResult`. */
export const needsYouViewSchema = z.discriminatedUnion("outcome", [
  z.object({
    outcome: z.literal(NeedsYouOutcome.Listed),
    notice: z.string().nullable(),
    /** By kind, then oldest first. */
    entries: z.array(needsYouEntrySchema),
    machines: z.array(needsYouMachineSchema),
  }),
  z.object({ outcome: z.literal(NeedsYouOutcome.Rejected), problems: z.array(z.string()) }),
]);

export type NeedsYouView = z.output<typeof needsYouViewSchema>;
export type NeedsYouEntry = z.output<typeof needsYouEntrySchema>;
export type NeedsYouRun = z.output<typeof needsYouRunSchema>;
export type NeedsYouMachine = z.output<typeof needsYouMachineSchema>;
export type WaitingWork = z.output<typeof waitingWorkSchema>;
