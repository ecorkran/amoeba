import { useInfiniteQuery, useQueryClient, type InfiniteData, type QueryKey } from "@tanstack/react-query";

import { joinPages, type ActivityList } from "./activity-list";
import type { ActivityPage } from "./activity-schemas";
import { ActivityOutcome, READ_INTERVAL_MS } from "./constants";
import { polling } from "./polling";
import { isSignedOut, readActivity, type ReadError, type ReadResult, type ReadState } from "./reads";

/** The older pages of a list, and what the page can do about them. */
export interface OlderLines {
  /** Whether any is on screen: then the list is not read again by itself (384 D6). */
  open: boolean;
  reading: boolean;
  /** Why the last try to read more gave none. */
  error: ReadError | null;
  /** Read the next page and add it below. */
  show: () => void;
  /** Go back to the first page and read it at once. */
  newest: () => Promise<unknown>;
}

export interface ActivityRead extends ReadState<ActivityList> {
  refetch: () => Promise<unknown>;
  older: OlderLines;
}

type Pages = InfiniteData<ReadResult<ActivityPage>, string | null>;

function hasOlder(pages: Pages | undefined): boolean {
  return pages !== undefined && pages.pages.length > 1;
}

/**
 * A list of what happened, narrowed by `document`. Its first page is read as every other
 * part of the page is; once an older one is on screen nothing is read until it is asked for.
 */
export function useActivity(key: QueryKey, document: Record<string, unknown>, enabled: boolean): ActivityRead {
  const client = useQueryClient();
  const query = useInfiniteQuery<ReadResult<ActivityPage>, ReadError, Pages, QueryKey, string | null>({
    queryKey: key,
    queryFn: ({ pageParam }) => readActivity(document, pageParam),
    initialPageParam: null,
    getNextPageParam: ({ data }) => (data.outcome === ActivityOutcome.Listed ? data.next : null),
    ...polling(enabled),
    refetchInterval: ({ state }) => (hasOlder(state.data) ? false : READ_INTERVAL_MS),
    // Being shown again reads what is stale, and older lines on screen never are.
    staleTime: ({ state }) => (hasOlder(state.data) ? Infinity : 0),
  });
  const { data, error, isFetchNextPageError, isFetchingNextPage, fetchNextPage, refetch } = query;
  // Said by the button that failed, unless the sign-in has ended, which stops the page.
  const isOlders = isFetchNextPageError && !isSignedOut(error?.failure);
  return {
    result: data === undefined ? undefined : joinPages(data.pages),
    error: isOlders ? null : error,
    refetch,
    older: {
      open: hasOlder(data),
      reading: isFetchingNextPage,
      error: isOlders ? error : null,
      show: () => {
        void fetchNextPage();
      },
      newest: () => {
        client.setQueryData<Pages>(key, (pages) =>
          pages === undefined
            ? undefined
            : { pages: pages.pages.slice(0, 1), pageParams: pages.pageParams.slice(0, 1) },
        );
        return refetch();
      },
    },
  };
}
