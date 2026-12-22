import { QueryClient, useQuery, type UseQueryResult } from "@tanstack/react-query";

import { READ_INTERVAL_MS } from "./constants";
import { readMachines, readSessions, type ReadError, type ReadResult } from "./reads";
import type { MachinesView, SessionsView } from "./schemas";

/**
 * One client for the page. A failed read is not retried: the next poll is the retry, and
 * the last good data stays, so a hub that goes away shows as "cannot reach", not a blank.
 */
export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: { queries: { retry: false, gcTime: Infinity } },
  });
}

export const MACHINES_KEY = ["view", "machines"] as const;
export const SESSIONS_KEY = ["view", "sessions"] as const;

/** Both reads, as a pair: what the page works from. */
export interface Reads {
  machines: UseQueryResult<ReadResult<MachinesView>, ReadError>;
  sessions: UseQueryResult<ReadResult<SessionsView>, ReadError>;
}

/**
 * Read both lists every {@link READ_INTERVAL_MS}. `refetchIntervalInBackground` is off, so a
 * hidden tab does not read; TanStack's focus manager follows `visibilitychange`, so
 * showing the tab again reads at once (the data is stale by then). `enabled` is false
 * while signing in and after the hub says the browser is signed out.
 */
export function useReads(enabled: boolean): Reads {
  const options = {
    enabled,
    refetchInterval: READ_INTERVAL_MS,
    refetchIntervalInBackground: false,
    refetchOnWindowFocus: true,
    staleTime: 0,
  } as const;
  const machines = useQuery<ReadResult<MachinesView>, ReadError>({
    queryKey: MACHINES_KEY,
    queryFn: readMachines,
    ...options,
  });
  const sessions = useQuery<ReadResult<SessionsView>, ReadError>({
    queryKey: SESSIONS_KEY,
    queryFn: readSessions,
    ...options,
  });
  return { machines, sessions };
}
