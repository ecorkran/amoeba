/** Where the page talks to the hub (wire/protocol.py: VIEW_SIGN_IN_PATH, VIEW_CALL_PATH_PREFIX). */
export const SIGN_IN_PATH = "/view/sign-in";
export const CALL_PATH_PREFIX = "/view/call/";
/** The header the hub stamps its clock on (wire/protocol.py: HEADER_HUB_TIME). */
export const HEADER_HUB_TIME = "Amoeba-Hub-Time";

/** A request that has not been answered by now counts as no answer (380 UI Specifications). */
export const REQUEST_TIMEOUT_MS = 15_000;
/** How often what is on screen is read: both lists, or one session. */
export const READ_INTERVAL_MS = 5_000;

/** The refusal codes the page acts on; the hub may send others, which it shows as the hub's words. */
export const RefusalCode = {
  SignedOut: "signed_out",
  SignInRefused: "sign_in_refused",
  HubError: "hub_error",
} as const;
export type RefusalCode = (typeof RefusalCode)[keyof typeof RefusalCode];

/** What a session says it is doing (store/vocabulary.py: SessionState). */
export const SessionState = {
  Working: "working",
  Waiting: "waiting",
  Idle: "idle",
} as const;
export type SessionState = (typeof SessionState)[keyof typeof SessionState];

/** Who wrote a session's report (store/vocabulary.py: ReportSource). */
export const ReportSource = {
  Agent: "agent",
  Hook: "hook",
} as const;

/** Where recorded words were typed (store/vocabulary.py: SaidSource). */
export const SaidSource = {
  Session: "session",
  Page: "page",
} as const;

/** The operations the page reads (operations/page_calls.py), and the subjects of `list`. */
export const LIST_OPERATION = "list";
export const SESSION_OPERATION = "session";
export const ListSubject = {
  Machines: "machines",
  Sessions: "sessions",
  Programs: "programs",
  Members: "members",
  Standing: "standing",
  Rules: "rules",
  Mandates: "mandates",
} as const;
export type ListSubject = (typeof ListSubject)[keyof typeof ListSubject];

/** What the page knows of a checkout's rules files (operations/list_rules.py: RulesState). */
export const RulesState = {
  NoCheckout: "no_checkout",
  NoRules: "no_rules",
  NotReported: "not_reported",
  Unreadable: "unreadable",
  Listed: "listed",
} as const;
export type RulesState = (typeof RulesState)[keyof typeof RulesState];

/** Which members a standing answer reaches (store/vocabulary.py: StandingReach). */
export const StandingReach = {
  All: "all",
  Program: "program",
  Member: "member",
} as const;

/** What a member takes from one it depends on (store/vocabulary.py: ConsumedMode). */
export const ConsumedMode = {
  FromSource: "from_source",
  FromRelease: "from_release",
} as const;

/** What `session` came to (operations/session_models.py: SessionOutcome). */
export const SessionOutcome = {
  Shown: "shown",
  Ended: "ended",
  Rejected: "rejected",
} as const;

/** The rejection the page has its own words for (operations/session_models.py: SessionRejection). */
export const NO_SUCH_SESSION = "no_such_session";

/** Where a question stands (store/vocabulary.py: QuestionState). */
export const QuestionState = {
  Claimed: "claimed",
  Answered: "answered",
  WaitingOnPm: "waiting_on_pm",
  Closed: "closed",
  WaitingOnRequest: "waiting_on_request",
} as const;
export type QuestionState = (typeof QuestionState)[keyof typeof QuestionState];

/** Who answered a question (answering/values.py: AnsweredBy). */
export const AnsweredBy = {
  Answerer: "answerer",
  Pm: "pm",
} as const;
export type AnsweredBy = (typeof AnsweredBy)[keyof typeof AnsweredBy];

/** The page's third read and its two writes (operations/page_calls.py). */
export const NEEDS_YOU_OPERATION = "needs_you";
export const ANSWER_OPERATION = "answer";
export const DISMISS_OPERATION = "dismiss";
export const CARRY_STOP_OPERATION = "carry_stop";

/** What `needs_you` came to (operations/needs_you_models.py: NeedsYouOutcome). */
export const NeedsYouOutcome = {
  Listed: "listed",
  Rejected: "rejected",
} as const;

/** Why an entry waits on the PM (operations/needs_you_models.py: NeedsYouKind). */
export const NeedsYouKind = {
  Case: "case",
  Question: "question",
  Session: "session",
  UndeliveredMessage: "undelivered_message",
  RefusedResume: "refused_resume",
  PausedRun: "paused_run",
} as const;
export type NeedsYouKind = (typeof NeedsYouKind)[keyof typeof NeedsYouKind];

/** What the PM has to do about an entry, in the order they are listed (operations/needs_you_models.py: NeedsYouPart). */
export const NeedsYouPart = {
  Decide: "decide",
  Release: "release",
  ByHand: "by_hand",
  NoQuestion: "no_question",
} as const;
export type NeedsYouPart = (typeof NeedsYouPart)[keyof typeof NeedsYouPart];

/** What stands still until an entry is cleared, in the order within a part (operations/needs_you_models.py: Stalls). */
export const Stalls = {
  Run: "run",
  Mandate: "mandate",
  Session: "session",
  None: "none",
} as const;
export type Stalls = (typeof Stalls)[keyof typeof Stalls];

/** What became of a message of the user's (store/vocabulary.py: UserMessageState). */
export const UserMessageState = {
  Open: "open",
  Answered: "answered",
  Cancelled: "cancelled",
  Expired: "expired",
  Undelivered: "undelivered",
} as const;
export type UserMessageState = (typeof UserMessageState)[keyof typeof UserMessageState];

/** When a session sees what is written to it now (operations/user_message_models.py: Writing). */
export const Writing = {
  ToldAtOnce: "told_at_once",
  WhenItChecks: "when_it_checks",
  Behind: "behind",
  Ended: "ended",
} as const;
export type Writing = (typeof Writing)[keyof typeof Writing];

/** The two writes for a session, which only the page has (operations/page_calls.py). */
export const WRITE_TO_SESSION_OPERATION = "write_to_session";
export const CANCEL_MESSAGE_OPERATION = "cancel_message";

/** The longest text of a message, in Unicode characters (operations/message_models.py: MAX_BODY_LENGTH). */
export const MESSAGE_MAX_CHARS = 4000;

/** What `write_to_session` came to (operations/user_message_models.py: WriteToSessionOutcome). */
export const WriteToSessionOutcome = {
  Sent: "sent",
  Rejected: "rejected",
} as const;

/** The one rejection made before the hub looks for the message's key (WriteToSessionRejection). */
export const MALFORMED = "malformed";

/** What `cancel_message` came to (operations/user_message_models.py: CancelMessageOutcome). */
export const CancelMessageOutcome = {
  Cancelled: "cancelled",
  Rejected: "rejected",
} as const;

/** What `carry_stop` came to (operations/mandate_models.py: CarryStopOutcome). */
export const CarryStopOutcome = {
  Stopped: "stopped",
  /** It had ended already. */
  Unchanged: "unchanged",
  Rejected: "rejected",
} as const;

/** Gives a mandate to a session, which only the page does in one press (operations/page_calls.py). */
export const GIVE_MANDATE_OPERATION = "give_mandate";

/** What `give_mandate` came to (operations/page_mandate_models.py: GiveMandateOutcome). */
export const GiveMandateOutcome = {
  Given: "given",
  Rejected: "rejected",
} as const;

/** In which order the slices of an initiative are done (store/mandate_values.py: WorkOrder). */
export const WorkOrder = {
  Slices: "slices",
  Phases: "phases",
} as const;
export type WorkOrder = (typeof WorkOrder)[keyof typeof WorkOrder];

/** What is done of a slice, in order (store/mandate_values.py: StepPhase). */
export const StepPhase = {
  Design: "design",
  Tasks: "tasks",
  Build: "build",
} as const;
export type StepPhase = (typeof StepPhase)[keyof typeof StepPhase];

/** Where a step of a mandate stands (store/mandate_values.py: StepState). */
export const StepState = {
  Claimed: "claimed",
  Done: "done",
  Failed: "failed",
  Left: "left",
} as const;
export type StepState = (typeof StepState)[keyof typeof StepState];

/** The highest number of an initiative or a slice, and the most places to stop at (operations/mandate_parts.py:
 * PlanNumber, STOPS_MAX). */
export const PLAN_NUMBER_MAX = 999999;
export const STOPS_MAX = 50;

/** What a machine will do at its next call (operations/needs_you_models.py: WaitingWorkKind). */
export const WaitingWorkKind = {
  Answer: "answer",
  Question: "question",
} as const;
export type WaitingWorkKind = (typeof WaitingWorkKind)[keyof typeof WaitingWorkKind];

/** What `answer` came to (operations/answer.py: AnswerOutcome). */
export const AnswerOutcome = {
  Recorded: "recorded",
  Rejected: "rejected",
} as const;

/** What handing an answer over came to (store/vocabulary.py: ResumeOutcome). */
export const ResumeOutcome = {
  Resumed: "resumed",
  Refused: "refused",
  NotDelivered: "not_delivered",
} as const;

/** What `dismiss` came to (operations/dismiss.py: DismissOutcome). */
export const DismissOutcome = {
  Dismissed: "dismissed",
  Unchanged: "unchanged",
  Rejected: "rejected",
} as const;

/** What happened, and the write that marks answers read (operations/page_calls.py). */
export const ACTIVITY_OPERATION = "activity";
export const MARK_READ_OPERATION = "mark_read";

/** What `activity` came to (operations/activity_models.py: ActivityOutcome). */
export const ActivityOutcome = {
  Listed: "listed",
  Shown: "shown",
  Rejected: "rejected",
} as const;

/** The rejection the page has its own words for (operations/activity_models.py: ActivityRejection). */
export const NO_SUCH_RECORD = "no_such_record";

/** What a line is filtered by (store/vocabulary.py: ActivityKind). */
export const ActivityKind = {
  Request: "request",
  Note: "note",
  Question: "question",
  AmoebaAnswer: "amoeba_answer",
  PmAnswer: "pm_answer",
  Standing: "standing",
  Release: "release",
  Wake: "wake",
  Report: "report",
  Said: "said",
  Message: "message",
  Case: "case",
} as const;
export type ActivityKind = (typeof ActivityKind)[keyof typeof ActivityKind];

/** What happened (store/vocabulary.py: ActivityEvent). */
export const ActivityEvent = {
  RequestSent: "request_sent",
  RequestEnded: "request_ended",
  NoteSent: "note_sent",
  QuestionAsked: "question_asked",
  QuestionClosed: "question_closed",
  AmoebaAnswered: "amoeba_answered",
  PmAnswered: "pm_answered",
  StandingGiven: "standing_given",
  ReleaseReported: "release_reported",
  ReleaseVersioned: "release_versioned",
  WakeStarted: "wake_started",
  SessionReported: "session_reported",
  UserSaid: "user_said",
  MessageSent: "message_sent",
  MessageEnded: "message_ended",
  CaseOpened: "case_opened",
  CaseClosed: "case_closed",
} as const;
export type ActivityEvent = (typeof ActivityEvent)[keyof typeof ActivityEvent];

/** The reason of a question the PM closed, whose text is then theirs (store/vocabulary.py: ClosedReason). */
export const DISMISSED = "dismissed";

/** Where a case stands: a question an agent handed to the PM (store/case_values.py: CaseState). */
export const CaseState = {
  Judging: "judging",
  Settled: "settled",
  ForPm: "for_pm",
  Closed: "closed",
} as const;
export type CaseState = (typeof CaseState)[keyof typeof CaseState];

/** Why a case is the PM's (store/case_values.py: CaseReason). */
export const CaseReason = {
  LeftToPm: "left_to_pm",
  Declined: "declined",
  ModelFailed: "model_failed",
  NoReply: "no_reply",
  TurnLimit: "turn_limit",
  OtherHook: "other_hook",
  MemberUnknown: "member_unknown",
  DecisionsStopped: "decisions_stopped",
  NoGrant: "no_grant",
  Unclear: "unclear",
  CheckFailed: "check_failed",
  MandateHeld: "mandate_held",
  MandateEnded: "mandate_ended",
} as const;
export type CaseReason = (typeof CaseReason)[keyof typeof CaseReason];

/** What a question that the judge left to the PM needs of them (store/case_values.py: CaseNeeds). */
export const CaseNeeds = {
  Decision: "decision",
  Release: "release",
  ByHand: "by_hand",
  Nothing: "nothing",
} as const;
export type CaseNeeds = (typeof CaseNeeds)[keyof typeof CaseNeeds];

/** How a case that waited for the PM ended (store/case_values.py: CaseClosedReason). */
export const CaseClosedReason = {
  HeWrote: "he_wrote",
  Aged: "aged",
  Answered: "answered",
  Dismissed: "dismissed",
  MovedOn: "moved_on",
} as const;
export type CaseClosedReason = (typeof CaseClosedReason)[keyof typeof CaseClosedReason];

/** The door a call came through (store/vocabulary.py: Door). */
export const Door = {
  Cli: "cli",
  Mcp: "mcp",
  Page: "page",
} as const;
export type Door = (typeof Door)[keyof typeof Door];

/** What a decision rests on (store/case_values.py: BasisKind). */
export const BasisKind = {
  Standing: "standing",
  Said: "said",
  LookUp: "look_up",
  Rule: "rule",
  Judgment: "judgment",
  Mandate: "mandate",
} as const;

/** What `mark_read` came to (operations/mark_read.py: MarkReadOutcome). */
export const MarkReadOutcome = {
  Moved: "moved",
  Unchanged: "unchanged",
  Rejected: "rejected",
} as const;
