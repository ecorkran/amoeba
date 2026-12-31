import { z } from "zod";

import { BasisKind, CaseClosedReason, CaseNeeds, CaseReason, CaseState, Door } from "./constants";
import { hubTimestamp } from "./schemas";

const basisWords = {
  given_at: hubTimestamp,
  /** Empty for a rules file that was named with none of its words. */
  text: z.string(),
  question: z.string().nullable(),
};
const numbered = { number: z.number().int(), path: z.null(), ...basisWords };

/** `operations/case_models.py: BasisView`: a number for what has one, a path for a rules file, and neither for
 * Amoeba's own judgment. */
const basisSchema = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal(BasisKind.Standing), ...numbered }),
  z.object({ kind: z.literal(BasisKind.Said), ...numbered }),
  z.object({ kind: z.literal(BasisKind.LookUp), ...numbered }),
  z.object({ kind: z.literal(BasisKind.Mandate), ...numbered }),
  z.object({ kind: z.literal(BasisKind.Rule), number: z.null(), path: z.string(), ...basisWords }),
  z.object({ kind: z.literal(BasisKind.Judgment), number: z.null(), path: z.null(), ...basisWords }),
]);

/** `operations/case_models.py: CaseView`: a question an agent handed to the PM, whole. */
export const caseSchema = z.object({
  programs: z.array(z.string()),
  directory: z.string(),
  opened_at: hubTimestamp,
  /** The agent's line that handed something over. */
  asked: z.string(),
  /** The agent's closing message, as the judge was shown it. */
  message: z.string(),
  message_cut: z.boolean(),
  state: z.enum(CaseState),
  reason: z.enum(CaseReason).nullable(),
  /** What failed, why the decision was withheld, or the agent's message when it declined. */
  detail: z.string().nullable(),
  /** What Amoeba decided, what it recommends when that was withheld, or why it left the case to the PM. */
  decision: z.string().nullable(),
  /** What a question that the judge left to the PM needs of them, the question in one sentence, and what Amoeba would
   * do; null for any other case. */
  needs: z.enum(CaseNeeds).nullable(),
  question: z.string().nullable(),
  recommendation: z.string().nullable(),
  /** Null for a case that was never settled. */
  decision_no: z.number().int().nullable(),
  decided_at: hubTimestamp.nullable(),
  based_on: z.array(basisSchema),
  /** What the judge looked up, in the order it asked. */
  look_ups: z.array(
    z.object({
      number: z.number().int(),
      name: z.string(),
      /** As the model gave them. */
      arguments: z.record(z.string(), z.unknown()),
      /** False when it could not be told. */
      known: z.boolean(),
      /** One line that code wrote; empty when there is none. */
      fact: z.string(),
      answer: z.string(),
      /** Whether this is less than the whole answer. */
      cut: z.boolean(),
      /** Null when it did not finish. */
      seconds: z.number().nullable(),
    }),
  ),
  model: z.string().nullable(),
  cost_usd: z.number().nullable(),
  seconds: z.number().nullable(),
  closed: z
    .object({
      reason: z.enum(CaseClosedReason),
      at: hubTimestamp,
      /** The record of the PM's words that closed it; null for any other end. */
      said: z.number().int().nullable(),
      /** Those words, an answer that came with no record, or the reason of a dismissal. */
      words: z.string().nullable(),
      /** The door it came through; null for words typed in the session, and when it aged. */
      via: z.enum(Door).nullable(),
      /** Whether the answer was "Do this". */
      took_recommendation: z.boolean(),
    })
    .nullable(),
});

export type Case = z.output<typeof caseSchema>;
