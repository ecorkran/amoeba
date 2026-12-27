import { skipToken, useQuery } from "@tanstack/react-query";

import type { Address } from "../address/addresses";
import type { ActivityFilters } from "../address/filters";
import type { ActivityRecordView } from "./activity-schemas";
import { READ_INTERVAL_MS } from "./constants";
import type { Menus } from "./menus";
import { pageRead, type PageRead } from "./page-read";
import { polling } from "./polling";
import { readActivityRecord, readMenus, type ReadError, type ReadResult, type ReadState } from "./reads";
import { useActivity, type ActivityRead } from "./use-activity";

const ACTIVITY_KEY = ["view", "activity"] as const;
const UNREAD_KEY = ["view", "activity_unread"] as const;
const RECORD_KEY = ["view", "activity_record"] as const;
const MENUS_KEY = ["view", "activity_menus"] as const;

const NO_FILTERS: ActivityFilters = {};
const UNREAD_ONLY = { unread: true } as const;

/** What the activity and one record of it are shown from. */
export interface ActivityReads {
  activity: ActivityRead;
  /** The answers the PM has not marked read. */
  unread: ActivityRead;
  record: PageRead<ActivityRecordView>;
  /** Read when either is opened or its tab is shown again; on the timer only while that fails. */
  menus: ReadState<Menus>;
}

/** Read what is on screen of the activity: the list and the part set apart, or one record. */
export function useActivityReads(enabled: boolean, shown: Address): ActivityReads {
  const listed = enabled && shown.kind === "activity";
  const filters = shown.kind === "activity" ? shown.filters : NO_FILTERS;
  const record = shown.kind === "activity_record" ? shown.record : null;
  const one = useQuery<ReadResult<ActivityRecordView>, ReadError>({
    queryKey: [...RECORD_KEY, record],
    queryFn: record === null ? skipToken : () => readActivityRecord(record),
    ...polling(enabled && record !== null),
  });
  const menus = useQuery<ReadResult<Menus>, ReadError>({
    queryKey: MENUS_KEY,
    queryFn: readMenus,
    ...polling(listed || (enabled && record !== null)),
    refetchInterval: ({ state }) => (state.status === "success" ? false : READ_INTERVAL_MS),
  });
  return {
    activity: useActivity([...ACTIVITY_KEY, filters], { ...filters }, listed),
    unread: useActivity(UNREAD_KEY, UNREAD_ONLY, listed),
    record: pageRead(one),
    menus: { result: menus.data, error: menus.error },
  };
}
