import { QueryClient, skipToken, useQuery } from "@tanstack/react-query";

import type { Address } from "../address/addresses";
import type { MandatesView } from "./mandate-schemas";
import type { NeedsYouView } from "./needs-you-schemas";
import { pageRead, type PageRead } from "./page-read";
import { polling } from "./polling";
import {
  readMachines,
  readMandates,
  readNeedsYou,
  readSession,
  readSessions,
  type ReadError,
  type ReadResult,
} from "./reads";
import type { MachinesView, SessionsView } from "./schemas";
import type { SessionView } from "./session-schemas";
import { useActivityReads, type ActivityReads } from "./use-activity-reads";
import { useKnownReads, type KnownReads } from "./use-known-reads";

/**
 * One client for the page. A failed read is not retried: the next poll is the retry, and
 * the last good data stays, so a hub that goes away shows as "cannot reach", not a blank.
 */
export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: { queries: { retry: false, gcTime: Infinity } },
  });
}

const MACHINES_KEY = ["view", "machines"] as const;
const SESSIONS_KEY = ["view", "sessions"] as const;
const SESSION_KEY = ["view", "session"] as const;
const NEEDS_YOU_KEY = ["view", "needs_you"] as const;
const MANDATES_KEY = ["view", "mandates"] as const;

/**
 * What the page works from: the board's two lists, the open session, what needs the PM
 * and what goes on without them, what happened, and how Amoeba is set up. Each has a result only
 * once its part of the page was shown.
 */
export interface Reads extends ActivityReads, KnownReads {
  machines: PageRead<MachinesView>;
  sessions: PageRead<SessionsView>;
  session: PageRead<SessionView>;
  needsYou: PageRead<NeedsYouView>;
  mandates: PageRead<MandatesView>;
}

/** The running sessions, read while `enabled`: for the board, and to pick one to send to. */
export function useSessionsRead(enabled: boolean): PageRead<SessionsView> {
  return pageRead(
    useQuery<ReadResult<SessionsView>, ReadError>({
      queryKey: SESSIONS_KEY,
      queryFn: readSessions,
      ...polling(enabled),
    }),
  );
}

/**
 * Read what is on screen: what the page's address, `shown`, names. `enabled` is false while
 * signing in and after the hub says the browser is signed out.
 */
export function useReads(enabled: boolean, shown: Address): Reads {
  const sessionId = shown.kind === "session" ? shown.sessionId : null;
  const onBoard = shown.kind === "board";
  const machines = useQuery<ReadResult<MachinesView>, ReadError>({
    queryKey: MACHINES_KEY,
    queryFn: readMachines,
    // The setup has the same section of machines.
    ...polling(enabled && (onBoard || shown.kind === "known")),
  });
  const sessions = useSessionsRead(enabled && onBoard);
  const session = useQuery<ReadResult<SessionView>, ReadError>({
    queryKey: [...SESSION_KEY, sessionId],
    queryFn: sessionId === null ? skipToken : () => readSession(sessionId),
    ...polling(enabled && sessionId !== null),
  });
  const needsYou = useQuery<ReadResult<NeedsYouView>, ReadError>({
    queryKey: NEEDS_YOU_KEY,
    queryFn: readNeedsYou,
    ...polling(enabled && shown.kind === "needs_you"),
  });
  const mandates = useQuery<ReadResult<MandatesView>, ReadError>({
    queryKey: MANDATES_KEY,
    queryFn: readMandates,
    ...polling(enabled && shown.kind === "needs_you"),
  });
  const happened = useActivityReads(enabled, shown);
  const known = useKnownReads(enabled, shown);
  return {
    machines: pageRead(machines),
    sessions,
    session: pageRead(session),
    needsYou: pageRead(needsYou),
    mandates: pageRead(mandates),
    ...happened,
    ...known,
  };
}
