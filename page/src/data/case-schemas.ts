import { z } from "zod";

import { BasisKind, CaseClosedReason, CaseReason, CaseState } from "./constants";
import { hubTimestamp } from "./schemas";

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
  /** What failed, or the agent's message when it declined. */
  detail: z.string().nullable(),
  /** What Amoeba decided, or why it left the case to the PM. */
  decision: z.string().nullable(),
  /** Null for a case that was never settled. */
  decision_no: z.number().int().nullable(),
  decided_at: hubTimestamp.nullable(),
  based_on: z.array(
    z.object({
      kind: z.enum(BasisKind),
      number: z.number().int(),
      given_at: hubTimestamp,
      text: z.string(),
      question: z.string().nullable(),
    }),
  ),
  model: z.string().nullable(),
  cost_usd: z.number().nullable(),
  seconds: z.number().nullable(),
  closed: z
    .object({
      reason: z.enum(CaseClosedReason),
      at: hubTimestamp,
      /** The record of the words that closed it, and those words; null when it aged. */
      said: z.number().int().nullable(),
      words: z.string().nullable(),
    })
    .nullable(),
});
