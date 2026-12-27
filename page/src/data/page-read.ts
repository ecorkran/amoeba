import type { UseQueryResult } from "@tanstack/react-query";

import type { ReadError, ReadResult, ReadState } from "./reads";

/** One read of the page's: its newest good result, the error of a read after it, and a way to read now. */
export interface PageRead<T> extends ReadState<T> {
  refetch: () => Promise<unknown>;
}

export function pageRead<T>({ data, error, refetch }: UseQueryResult<ReadResult<T>, ReadError>): PageRead<T> {
  return { result: data, error, refetch };
}
