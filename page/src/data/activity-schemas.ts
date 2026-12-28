import { z } from "zod";

import { ActivityEvent, ActivityKind, ActivityOutcome } from "./constants";
import { caseSchema } from "./case-schemas";
import { userMessageSchema } from "./message-schemas";
import { hubTimestamp, memberNameSchema, standingRowSchema } from "./schemas";
import { saidRecordSchema, sessionReportLineSchema } from "./session-schemas";

/** `operations/activity_models.py: ActivityLineView`. */
export const activityLineSchema = z.object({
  event: z.enum(ActivityEvent),
  kind: z.enum(ActivityKind),
  /** With the kind, what names the line's record: `<kind>:<id>`. */
  id: z.string(),
  at: hubTimestamp,
  member: memberNameSchema.nullable(),
  to: memberNameSchema.nullable(),
  to_program: z.string().nullable(),
  programs: z.array(z.string()),
  machine: z.string().nullable(),
  session: z.string().nullable(),
  text: z.string().nullable(),
  /** What `text` answers or ends. */
  about: z.string().nullable(),
  text_cut: z.boolean(),
  /** What has become of the record by now. */
  state: z.string().nullable(),
  detail: z.string().nullable(),
});

const rejectedSchema = z.object({
  outcome: z.literal(ActivityOutcome.Rejected),
  rejection: z.string(),
  problems: z.array(z.string()),
});

const listedSchema = z.object({
  outcome: z.literal(ActivityOutcome.Listed),
  notice: z.string().nullable(),
  /** Newest first. */
  lines: z.array(activityLineSchema),
  /** Where older lines go on; null only when there is nothing older to look at. */
  next: z.string().nullable(),
  /** These three are set only for the unread answers and cases. */
  unread_count: z.number().int().nullable(),
  read_through: z.number().int().nullable(),
  cases_read_through: z.number().int().nullable(),
});

/** `operations/activity_models.py: ActivityResult`, for a list. */
export const activityPageSchema = z.discriminatedUnion("outcome", [listedSchema, rejectedSchema]);

/** `operations/said_models.py: AttachedSaid`: the user's words a message names. */
const attachedSaidSchema = z
  .object({
    number: z.number().int(),
    /** Null when the words have expired. */
    record: saidRecordSchema.omit({ id: true }).nullable(),
  })
  .nullable();

/** `operations/message_results.py: RequestView`; its members are ids. */
const requestSchema = z.object({
  from_member: z.string(),
  to_member: z.string(),
  parent_id: z.string().nullable(),
  subject: z.string(),
  body: z.string(),
  state: z.string(),
  result: z.string().nullable(),
  result_commit: z.string().nullable(),
  result_version: z.string().nullable(),
  reason: z.string().nullable(),
  created_at: hubTimestamp,
  accepted_at: hubTimestamp.nullable(),
  state_changed_at: hubTimestamp,
  expires_at: hubTimestamp,
  said: attachedSaidSchema,
});

/** `operations/message_results.py: NoteView`; its members are ids. */
const noteSchema = z.object({
  from_member: z.string(),
  to_member: z.string().nullable(),
  to_program: z.string().nullable(),
  subject: z.string(),
  body: z.string(),
  created_at: hubTimestamp,
  said: attachedSaidSchema,
});

/** `operations/activity_models.py: ActivityQuestion`. */
const questionSchema = z.object({
  run_id: z.string(),
  paused_at: z.string(),
  slice_label: z.string().nullable(),
  question: z.string(),
  state: z.string(),
  waiting_reason: z.string().nullable(),
  waiting_detail: z.string().nullable(),
  closed_reason: z.string().nullable(),
  closed_detail: z.string().nullable(),
  closed_at: hubTimestamp.nullable(),
  asked_at: hubTimestamp,
  request_id: z.string().nullable(),
  /** Each as a record's name: `pm_answer:2`. */
  answers: z.array(z.string()),
});

/** `operations/decisions_models.py: AnswererBasis`, or `PmBasis`. */
const basisSchema = z.union([
  z.object({
    cited: z.array(z.object({ id: z.string(), source: z.string(), date: hubTimestamp })),
    check_verdict: z.string().nullable(),
    check_reason: z.string().nullable(),
  }),
  z.object({ waiting_reason: z.string(), waiting_detail: z.string().nullable() }),
]);

/** `operations/decisions_models.py: DecisionsRecord`. */
const answerSchema = z.object({
  seq: z.number().int(),
  recorded_at: hubTimestamp,
  run_id: z.string(),
  paused_at: z.string(),
  slice_label: z.string().nullable(),
  question: z.string(),
  via: z.string().nullable(),
  answer: z.string(),
  prior_answer_seq: z.number().int().nullable(),
  based_on: basisSchema.nullable(),
  resume: z.object({
    outcome: z.string().nullable(),
    detail: z.string().nullable(),
    at: hubTimestamp.nullable(),
  }),
  retracted_at: hubTimestamp.nullable(),
  retract_reason: z.string().nullable(),
  request_id: z.string().nullable(),
});

/** `operations/report_release_models.py: ReleaseReport`. */
const releaseSchema = z.object({
  commit: z.string(),
  version: z.string().nullable(),
  changed: z.string(),
  touched: z.array(z.string()),
  reported_at: hubTimestamp,
  versioned_at: hubTimestamp.nullable(),
});

/** `operations/activity_models.py: ActivityWake`. */
const wakeSchema = z.object({
  directory: z.string().nullable(),
  started_at: hubTimestamp,
  deadline_at: hubTimestamp,
  ended_at: hubTimestamp.nullable(),
  outcome: z.string().nullable(),
  exit_code: z.number().int().nullable(),
  detail: z.string().nullable(),
});

const wordsSchema = saidRecordSchema.extend({
  /** Null, as the directory is, for words typed on the page. */
  machine: z.string().nullable(),
  directory: z.string().nullable(),
  expires_at: hubTimestamp,
});

/** What a record holds beside its one view. */
const everyKind = {
  id: z.string(),
  member: memberNameSchema.nullable(),
  machine: z.string().nullable(),
  session: z.string().nullable(),
};

/** `operations/activity_models.py: ActivityRecord`: exactly the view of its kind is set. */
const recordSchema = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal(ActivityKind.Request), request: requestSchema, ...everyKind }),
  z.object({ kind: z.literal(ActivityKind.Note), note: noteSchema, ...everyKind }),
  z.object({ kind: z.literal(ActivityKind.Question), question: questionSchema, ...everyKind }),
  z.object({
    kind: z.enum([ActivityKind.AmoebaAnswer, ActivityKind.PmAnswer]),
    answer: answerSchema,
    ...everyKind,
  }),
  z.object({ kind: z.literal(ActivityKind.Standing), standing: standingRowSchema, ...everyKind }),
  z.object({ kind: z.literal(ActivityKind.Release), release: releaseSchema, ...everyKind }),
  z.object({ kind: z.literal(ActivityKind.Wake), wake: wakeSchema, ...everyKind }),
  z.object({ kind: z.literal(ActivityKind.Report), report: sessionReportLineSchema, ...everyKind }),
  z.object({ kind: z.literal(ActivityKind.Said), said: wordsSchema, ...everyKind }),
  z.object({ kind: z.literal(ActivityKind.Message), message: userMessageSchema, ...everyKind }),
  z.object({ kind: z.literal(ActivityKind.Case), case: caseSchema, ...everyKind }),
]);

/** `operations/activity_models.py: ActivityResult`, for one record. */
export const activityRecordSchema = z.discriminatedUnion("outcome", [
  z.object({
    outcome: z.literal(ActivityOutcome.Shown),
    notice: z.string().nullable(),
    record: recordSchema,
  }),
  rejectedSchema,
]);

export type ActivityLineView = z.output<typeof activityLineSchema>;
export type ActivityPage = z.output<typeof activityPageSchema>;
export type ActivityRejected = z.output<typeof rejectedSchema>;
export type ActivityRecordView = z.output<typeof activityRecordSchema>;
export type ActivityRecord = z.output<typeof recordSchema>;
export type AttachedSaid = NonNullable<z.output<typeof attachedSaidSchema>>;
