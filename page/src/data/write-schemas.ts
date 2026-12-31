import { z } from "zod";

import {
  AnswerOutcome,
  CancelMessageOutcome,
  CarryStopOutcome,
  DismissOutcome,
  MarkReadOutcome,
  ResumeOutcome,
  WriteToSessionOutcome,
  Writing,
} from "./constants";
import { userMessageSchema } from "./message-schemas";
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
      /** The answer's number, which `amoeba retract` takes; null for a case, whose answer is no precedent. */
      answer_seq: z.number().int().nullable(),
      /** What came of handing it over, when that is known at once: the machine was removed. */
      resume: z.object({ outcome: z.enum(ResumeOutcome), detail: z.string().nullable() }).nullable(),
      waiting_on_machine: z
        .object({ machine: z.string(), last_called_at: hubTimestamp.nullable() })
        .nullable(),
      /** `operations/answer_case.py: AnsweredCase`; null for a run. Words typed on the page always have a record. */
      case: z.object({ said: z.number().int(), writing: z.enum(Writing), stays_open: z.boolean() }).nullable(),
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

/** `operations/mandate_models.py: CarryStopResult`. `run` is the one under way, which goes on by itself. */
export const carryStopResultSchema = z.discriminatedUnion("outcome", [
  z.object({ outcome: z.literal(CarryStopOutcome.Stopped), run: z.string().nullable() }),
  z.object({ outcome: z.literal(CarryStopOutcome.Unchanged), run: z.string().nullable() }),
  z.object({ outcome: z.literal(CarryStopOutcome.Rejected), problems: z.array(z.string()) }),
]);

/** `operations/mark_read.py: MarkReadResult`. */
export const markReadResultSchema = z.discriminatedUnion("outcome", [
  z.object({ outcome: z.literal(MarkReadOutcome.Moved) }),
  z.object({ outcome: z.literal(MarkReadOutcome.Unchanged) }),
  z.object({ outcome: z.literal(MarkReadOutcome.Rejected), problems: z.array(z.string()) }),
]);

/** `operations/user_message_models.py: WriteToSessionResult`. */
export const writeToSessionResultSchema = z.discriminatedUnion("outcome", [
  z.object({ outcome: z.literal(WriteToSessionOutcome.Sent), message: userMessageSchema }),
  z.object({
    outcome: z.literal(WriteToSessionOutcome.Rejected),
    rejection: z.string(),
    problems: z.array(z.string()),
  }),
]);

/** `operations/user_message_models.py: CancelMessageResult`. */
export const cancelMessageResultSchema = z.discriminatedUnion("outcome", [
  z.object({ outcome: z.literal(CancelMessageOutcome.Cancelled), message: userMessageSchema }),
  z.object({ outcome: z.literal(CancelMessageOutcome.Rejected), problems: z.array(z.string()) }),
]);
