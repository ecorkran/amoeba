import { QueryClient, skipToken, useQuery, type UseQueryResult } from "@tanstack/react-query";

import type { Address } from "../address/addresses";
import type { ActivityFilters } from "../address/filters";
import type { NeedsYouView } from "./needs-you-schemas";
import { polling } from "./polling";
import { readMachines, readNeedsYou, readSession, readSessions, type ReadError, type ReadResult, type ReadState } from "./reads";
import type { MachinesView, SessionsView } from "./schemas";
import type { SessionView } from "./session-schemas";
import { useActivity, type ActivityRead } from "./use-activity";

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
const ACTIVITY_KEY = ["view", "activity"] as const;

/** One read of the page's: its newest good result, the error of a read after it, and a way to read now. */
export interface PageRead<T> extends ReadState<T> {
  refetch: () => Promise<unknown>;
}

/**
 * What the page works from: the board's two lists, the open session, what needs the PM, and
 * what happened. Each has a result only once its part of the page was shown.
 */
export interface Reads {
  machines: PageRead<MachinesView>;
  sessions: PageRead<SessionsView>;
  session: PageRead<SessionView>;
  needsYou: PageRead<NeedsYouView>;
  activity: ActivityRead;
}

const NO_FILTERS: ActivityFilters = {};

function pageRead<T>({ data, error, refetch }: UseQueryResult<ReadResult<T>, ReadError>): PageRead<T> {
  return { result: data, error, refetch };
}

/**
 * Read what is on screen: what the page's address, `shown`, names. `enabled` is false while
 * signing in and after the hub says the browser is signed out.
 */
export function useReads(enabled: boolean, shown: Address): Reads {
  const sessionId = shown.kind === "session" ? shown.sessionId : null;
  const lists = polling(enabled && shown.kind === "board");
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
  const needsYou = useQuery<ReadResult<NeedsYouView>, ReadError>({
    queryKey: NEEDS_YOU_KEY,
    queryFn: readNeedsYou,
    ...polling(enabled && shown.kind === "needs_you"),
  });
  const filters = shown.kind === "activity" ? shown.filters : NO_FILTERS;
  const activity = useActivity([...ACTIVITY_KEY, filters], { ...filters }, enabled && shown.kind === "activity");
  return {
    machines: pageRead(machines),
    sessions: pageRead(sessions),
    session: pageRead(session),
    needsYou: pageRead(needsYou),
    activity,
  };
}
