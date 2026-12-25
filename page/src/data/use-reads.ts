import { QueryClient, skipToken, useQuery, type UseQueryResult } from "@tanstack/react-query";

import { READ_INTERVAL_MS } from "./constants";
import { readMachines, readSession, readSessions, type ReadError, type ReadResult } from "./reads";
import type { MachinesView, SessionsView } from "./schemas";
import type { SessionView } from "./session-schemas";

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

/** One read of the page's: its newest good result, and the error of a read after it. */
export type Read<T> = UseQueryResult<ReadResult<T>, ReadError>;

/** What the page works from: the board's two lists, and the open session. */
export interface Reads {
  machines: Read<MachinesView>;
  sessions: Read<SessionsView>;
  session: Read<SessionView>;
}

/**
 * How a read repeats every {@link READ_INTERVAL_MS}. `refetchIntervalInBackground` is off, so
 * a hidden tab does not read; TanStack's focus manager follows `visibilitychange`, so
 * showing the tab again reads at once (the data is stale by then). A read that is enabled
 * again reads at once for the same reason.
 */
function polling(enabled: boolean) {
  return {
    enabled,
    refetchInterval: READ_INTERVAL_MS,
    refetchIntervalInBackground: false,
    refetchOnWindowFocus: true,
    staleTime: 0,
  } as const;
}

/**
 * Read what is on screen: the open session, or, with `sessionId` null, both lists. `enabled`
 * is false while signing in and after the hub says the browser is signed out.
 */
export function useReads(enabled: boolean, sessionId: string | null): Reads {
  const lists = polling(enabled && sessionId === null);
  const machines = useQuery<ReadResult<MachinesView>, ReadError>({
    queryKey: MACHINES_KEY,
    queryFn: readMachines,
    ...lists,
  });
  const sessions = useQuery<ReadResult<SessionsView>, ReadError>({
    queryKey: SESSIONS_KEY,
    queryFn: readSessions,
    ...lists,
  });
  const session = useQuery<ReadResult<SessionView>, ReadError>({
    queryKey: [...SESSION_KEY, sessionId],
    queryFn: sessionId === null ? skipToken : () => readSession(sessionId),
    ...polling(enabled && sessionId !== null),
  });
  return { machines, sessions, session };
}
