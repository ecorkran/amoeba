import { CALL_PATH_PREFIX, LIST_OPERATION, RefusalCode, SIGN_IN_PATH, type ListSubject } from "../data/constants";
import { bySubject, done, refused, stubHub, type RecordedRequest, type Route } from "./fake-hub";
import { listedBody } from "./activity";
import {
  answerRecordedBody,
  cancelledBody,
  carryStopBody,
  dismissResultBody,
  givenBody,
  MACHINES_BODY,
  mandatesBody,
  needsYouBody,
  sentBody,
  SESSIONS_BODY,
  sessionViewBody,
} from "./samples";

/** A hub whose answers a test can change as it goes. */
export interface PageHub {
  /** Whether the browser holds a cookie the hub accepts. */
  signedIn: boolean;
  /** What posting a code does; a `done` reply signs the browser in. */
  signIn: Route;
  /** What a signed-in browser's reads get; a signed-out one is refused. */
  machines: Route;
  sessions: Route;
  /** What a session's page gets, whichever session it asks for. */
  session: Route;
  needsYou: Route;
  programs: Route;
  /** How Amoeba is set up: `list programs` with `all`, and the other three lists. */
  allPrograms: Route;
  members: Route;
  standing: Route;
  rules: Route;
  mandates: Route;
  /** What happened, by the document asked for. */
  activity: (document: Record<string, unknown>) => Route;
  /** What the writes get. */
  answer: Route;
  dismiss: Route;
  carryStop: Route;
  markRead: Route;
  writeToSession: Route;
  cancelMessage: Route;
  giveMandate: Route;
  requests: RecordedRequest[];
}

const SIGNED_OUT: Route = refused(RefusalCode.SignedOut, "sign in", 401);

export function stubPageHub(initial: Partial<Omit<PageHub, "requests">> = {}): PageHub {
  const hub: PageHub = {
    signedIn: false,
    signIn: done({}),
    machines: done(MACHINES_BODY),
    sessions: done(SESSIONS_BODY),
    session: done(sessionViewBody()),
    needsYou: done(needsYouBody()),
    programs: done({ programs: [] }),
    allPrograms: done({ programs: [] }),
    members: done({ members: [] }),
    standing: done({ standing: [] }),
    rules: done({ rules: [] }),
    mandates: done(mandatesBody()),
    activity: () => done(listedBody()),
    answer: done(answerRecordedBody()),
    dismiss: done(dismissResultBody()),
    carryStop: done(carryStopBody()),
    markRead: done({ outcome: "moved", rejection: null, previous: 0, current: 1, cases_previous: 0, cases_current: 0, problems: [] }),
    writeToSession: done(sentBody()),
    cancelMessage: done(cancelledBody()),
    giveMandate: done(givenBody()),
    requests: [],
    ...initial,
  };
  hub.requests = stubHub({
    [SIGN_IN_PATH]: () => {
      if (hub.signIn.kind === "reply" && (hub.signIn.status ?? 200) === 200) hub.signedIn = true;
      return hub.signIn;
    },
    [CALL_PATH_PREFIX + "list"]: (body) =>
      hub.signedIn
        ? bySubject(hub)(body)
        : SIGNED_OUT,
    [CALL_PATH_PREFIX + "session"]: () => (hub.signedIn ? hub.session : SIGNED_OUT),
    [CALL_PATH_PREFIX + "needs_you"]: () => (hub.signedIn ? hub.needsYou : SIGNED_OUT),
    [CALL_PATH_PREFIX + "activity"]: (body) => {
      const { document } = body as { document: Record<string, unknown> }; // the page's own request shape
      return hub.signedIn ? hub.activity(document) : SIGNED_OUT;
    },
    [CALL_PATH_PREFIX + "mark_read"]: () => (hub.signedIn ? hub.markRead : SIGNED_OUT),
    [CALL_PATH_PREFIX + "answer"]: () => (hub.signedIn ? hub.answer : SIGNED_OUT),
    [CALL_PATH_PREFIX + "write_to_session"]: () => (hub.signedIn ? hub.writeToSession : SIGNED_OUT),
    [CALL_PATH_PREFIX + "cancel_message"]: () => (hub.signedIn ? hub.cancelMessage : SIGNED_OUT),
    [CALL_PATH_PREFIX + "give_mandate"]: () => (hub.signedIn ? hub.giveMandate : SIGNED_OUT),
    [CALL_PATH_PREFIX + "dismiss"]: () => (hub.signedIn ? hub.dismiss : SIGNED_OUT),
    [CALL_PATH_PREFIX + "carry_stop"]: () => (hub.signedIn ? hub.carryStop : SIGNED_OUT),
  });
  return hub;
}

/** The documents an operation was asked with, in order. */
export function documentsOf(hub: PageHub, operation: string): Record<string, unknown>[] {
  return hub.requests
    .filter((request) => request.path === CALL_PATH_PREFIX + operation)
    .map((request) => (request.body as { document: Record<string, unknown> }).document); // the page's own request shape
}

/** How often `list` was asked for this subject. */
export function listsOf(hub: PageHub, subject: ListSubject): number {
  return documentsOf(hub, LIST_OPERATION).filter((document) => document.subject === subject).length;
}

export function countOf(hub: PageHub, path: string): number {
  return hub.requests.filter((request) => request.path === path).length;
}
