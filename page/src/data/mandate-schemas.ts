import { z } from "zod";

import { GiveMandateOutcome, StepPhase, StepState, WorkOrder } from "./constants";
import { userMessageSchema } from "./message-schemas";
import { hubTimestamp, memberNameSchema } from "./schemas";

/** `operations/mandate_parts.py: MandateParts`: what the session was told to do. */
const mandatePartsSchema = z.object({
  initiative: z.number().int(),
  order: z.enum(WorkOrder),
  through: z.enum(StepPhase),
  last_slice: z.number().int().nullable(),
  stops: z.array(z.object({ slice: z.number().int(), phase: z.enum(StepPhase), passed: z.boolean() })),
  /** The user's words on anything else to stop at. */
  conditions: z.array(z.string()),
});

/** `operations/mandate_models.py: MandateView`, the keys the page shows. */
export const mandateSchema = z.object({
  mandate: z.number().int(),
  member: memberNameSchema,
  machine: z.string(),
  parts: mandatePartsSchema,
  /** The numbers of the user's records, and their words. */
  said: z.array(z.number().int()),
  words: z.string(),
  /** Set exactly while it is held: the case that asks the user, and its question. */
  hold: z.object({ case: z.number().int(), question: z.string() }).nullable(),
  state_changed_at: hubTimestamp,
  /** As of the last look at the plan; null before the first. */
  steps_left: z.number().int().nullable(),
  /** The step that was given last. */
  step: z
    .object({
      slice: z.number().int(),
      phase: z.enum(StepPhase),
      run_id: z.string(),
      state: z.enum(StepState),
      claimed_at: hubTimestamp,
      ended_at: hubTimestamp.nullable(),
    })
    .nullable(),
  /** Whether the session that carries it runs; null once it has ended. */
  session_lives: z.boolean().nullable(),
});

/** `operations/mandate_models.py: MandatesView`. */
export const mandatesViewSchema = z.object({
  /** Whether steps are given at all: `stand_in_decides` in the hub's config. */
  decides: z.boolean(),
  /** Set when a hold's question is shown, which can quote an agent. */
  notice: z.string().nullable(),
  mandates: z.array(mandateSchema),
});

/** `operations/page_mandate_models.py: GiveMandateResult`. */
export const giveMandateResultSchema = z.discriminatedUnion("outcome", [
  z.object({
    outcome: z.literal(GiveMandateOutcome.Given),
    mandate: mandateSchema,
    message: userMessageSchema,
  }),
  z.object({ outcome: z.literal(GiveMandateOutcome.Rejected), problems: z.array(z.string()) }),
]);

export type MandateParts = z.output<typeof mandatePartsSchema>;
export type Mandate = z.output<typeof mandateSchema>;
export type MandatesView = z.output<typeof mandatesViewSchema>;
