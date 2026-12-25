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

/** The operations the page reads (operations/page_calls.py), and the two subjects of `list`. */
export const LIST_OPERATION = "list";
export const SESSION_OPERATION = "session";
export const ListSubject = {
  Machines: "machines",
  Sessions: "sessions",
} as const;
export type ListSubject = (typeof ListSubject)[keyof typeof ListSubject];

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
