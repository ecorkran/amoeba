import { z } from "zod";

import { AnsweredBy, QuestionState, ReportSource, SaidSource, SessionOutcome, SessionState, Writing } from "./constants";
import { userMessageSchema } from "./message-schemas";
import { hubTimestamp, sessionRowSchema } from "./schemas";

/** `operations/session_models.py: EndedSession`. */
const endedSessionSchema = z.object({
  session_id: z.string(),
  member_id: z.string(),
  member_name: z.string().nullable(),
  machine: z.string(),
  /** Null for one that never reported, of which only messages are kept. */
  last_reported_at: hubTimestamp.nullable(),
});

/** `operations/session_models.py: SessionReportLine`. */
export const sessionReportLineSchema = z.object({
  state: z.enum(SessionState),
  line: z.string().nullable(),
  reported_at: hubTimestamp,
  source: z.enum(ReportSource),
});

/** `operations/said_models.py: SaidRecordView`, the keys the page shows. */
export const saidRecordSchema = z.object({
  id: z.number().int(),
  source: z.enum(SaidSource),
  text: z.string(),
  text_cut: z.boolean(),
  /** The agent's text before the words. */
  question: z.string().nullable(),
  question_cut: z.boolean(),
  written_at: hubTimestamp,
});

/** `operations/session_models.py: SessionQuestion`. */
const sessionQuestionSchema = z.object({
  run_id: z.string(),
  paused_at: z.string(),
  question: z.string(),
  slice_label: z.string().nullable(),
  state: z.enum(QuestionState),
  claimed_at: hubTimestamp,
  updated_at: hubTimestamp,
  answered_by: z.enum(AnsweredBy).nullable(),
  answer: z.string().nullable(),
  recorded_at: hubTimestamp.nullable(),
});

/** `operations/status_machine_models.py: MachineRunLine`, the keys the page shows. */
const machineRunSchema = z.object({
  run_id: z.string(),
  pipeline: z.string(),
  status: z.string(),
});

/** What every reply of `session` holds, whatever its outcome. */
const everyOutcome = {
  hub_door_version: z.number().int(),
  reports: z.array(sessionReportLineSchema),
  reports_more: z.boolean(),
  words: z.array(saidRecordSchema),
  words_more: z.boolean(),
  /** What the user wrote to the session on this page, newest first. */
  messages: z.array(userMessageSchema),
  messages_more: z.boolean(),
  questions: z.array(sessionQuestionSchema),
  questions_more: z.boolean(),
  runs: z.array(machineRunSchema),
  runs_reported_at: hubTimestamp.nullable(),
  runs_problem: z.string().nullable(),
  notice: z.string().nullable(),
  said_notice: z.string().nullable(),
};

/** `operations/session_models.py: SessionResult`. */
export const sessionViewSchema = z.discriminatedUnion("outcome", [
  z.object({ outcome: z.literal(SessionOutcome.Shown), session: sessionRowSchema, writing: z.enum(Writing), ...everyOutcome }),
  z.object({ outcome: z.literal(SessionOutcome.Ended), ended: endedSessionSchema, ...everyOutcome }),
  z.object({
    outcome: z.literal(SessionOutcome.Rejected),
    rejection: z.string(),
    problems: z.array(z.string()),
  }),
]);

export type SessionView = z.output<typeof sessionViewSchema>;
export type ShownSession = Extract<SessionView, { outcome: "shown" }>;
export type EndedSessionView = Extract<SessionView, { outcome: "ended" }>;
export type SessionReportLine = z.output<typeof sessionReportLineSchema>;
export type SaidRecord = z.output<typeof saidRecordSchema>;
export type SessionQuestion = z.output<typeof sessionQuestionSchema>;
export type MachineRun = z.output<typeof machineRunSchema>;
