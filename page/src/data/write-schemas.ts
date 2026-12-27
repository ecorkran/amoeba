import { z } from "zod";

import { AnswerOutcome, DismissOutcome, MarkReadOutcome, ResumeOutcome } from "./constants";
import { hubTimestamp } from "./schemas";

/**
 * `operations/answer.py: AnswerRecorded`. The claim to resume is always null on the page,
 * which has no machine to resume a run on.
 */
export const answerRecordedSchema = z.object({
  claim: z.null(),
  result: z.discriminatedUnion("outcome", [
    z.object({
      outcome: z.literal(AnswerOutcome.Recorded),
      /** The answer's number, which `amoeba retract` takes. */
      answer_seq: z.number().int(),
      /** What came of handing it over, when that is known at once: the machine was removed. */
      resume: z.object({ outcome: z.enum(ResumeOutcome), detail: z.string().nullable() }).nullable(),
      waiting_on_machine: z
        .object({ machine: z.string(), last_called_at: hubTimestamp.nullable() })
        .nullable(),
    }),
    z.object({ outcome: z.literal(AnswerOutcome.Rejected), problems: z.array(z.string()) }),
  ]),
});

/** `operations/dismiss.py: DismissResult`. */
export const dismissResultSchema = z.discriminatedUnion("outcome", [
  z.object({ outcome: z.literal(DismissOutcome.Dismissed) }),
  z.object({ outcome: z.literal(DismissOutcome.Unchanged) }),
  z.object({ outcome: z.literal(DismissOutcome.Rejected), problems: z.array(z.string()) }),
]);

/** `operations/mark_read.py: MarkReadResult`. */
export const markReadResultSchema = z.discriminatedUnion("outcome", [
  z.object({ outcome: z.literal(MarkReadOutcome.Moved) }),
  z.object({ outcome: z.literal(MarkReadOutcome.Unchanged) }),
  z.object({ outcome: z.literal(MarkReadOutcome.Rejected), problems: z.array(z.string()) }),
]);
