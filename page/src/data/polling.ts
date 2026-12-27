import { READ_INTERVAL_MS } from "./constants";

/**
 * How a read repeats every {@link READ_INTERVAL_MS}. `refetchIntervalInBackground` is off, so
 * a hidden tab does not read; TanStack's focus manager follows `visibilitychange`, so
 * showing the tab again reads at once (the data is stale by then). A read that is enabled
 * again reads at once for the same reason.
 */
export function polling(enabled: boolean) {
  return {
    enabled,
    refetchInterval: READ_INTERVAL_MS,
    refetchIntervalInBackground: false,
    refetchOnWindowFocus: true,
    staleTime: 0,
  } as const;
}
