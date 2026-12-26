import { CALL_PATH_PREFIX, RefusalCode, SIGN_IN_PATH } from "../data/constants";
import { bySubject, done, refused, stubHub, type RecordedRequest, type Route } from "./fake-hub";
import { answerRecordedBody, dismissResultBody, MACHINES_BODY, needsYouBody, SESSIONS_BODY, sessionViewBody } from "./samples";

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
  /** What the writes get. */
  answer: Route;
  dismiss: Route;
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
    answer: done(answerRecordedBody()),
    dismiss: done(dismissResultBody()),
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
        ? bySubject({ machines: hub.machines, sessions: hub.sessions })(body)
        : SIGNED_OUT,
    [CALL_PATH_PREFIX + "session"]: () => (hub.signedIn ? hub.session : SIGNED_OUT),
    [CALL_PATH_PREFIX + "needs_you"]: () => (hub.signedIn ? hub.needsYou : SIGNED_OUT),
    [CALL_PATH_PREFIX + "answer"]: () => (hub.signedIn ? hub.answer : SIGNED_OUT),
    [CALL_PATH_PREFIX + "dismiss"]: () => (hub.signedIn ? hub.dismiss : SIGNED_OUT),
  });
  return hub;
}

export function countOf(hub: PageHub, path: string): number {
  return hub.requests.filter((request) => request.path === path).length;
}
