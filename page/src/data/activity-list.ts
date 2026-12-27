import type { ActivityLineView, ActivityPage, ActivityRejected } from "./activity-schemas";
import { ActivityOutcome } from "./constants";
import type { ReadResult } from "./reads";

/** The pages read so far as one list; what is said of the whole is the first page's. */
export interface ActivityListed {
  outcome: typeof ActivityOutcome.Listed;
  /** What the texts are, each notice once. */
  notices: readonly string[];
  /** Newest first. */
  lines: readonly ActivityLineView[];
  /** Whether there is anything older to look at. */
  more: boolean;
  /** How far back the hub looked when its last page had no line, else null. */
  lookedBackTo: Date | null;
  unreadCount: number | null;
  readThrough: number | null;
}

export type ActivityList = ActivityListed | ActivityRejected;

/** A notice that holds another says both, so the other is left out. */
function noticesOf(pages: readonly { notice: string | null }[]): string[] {
  const notices = [...new Set(pages.flatMap(({ notice }) => (notice === null ? [] : [notice])))];
  return notices.filter((notice) => !notices.some((other) => other !== notice && other.includes(notice)));
}

/** The time of a position, `<time>,<event>,<id>`. */
function timeOf(position: string): Date {
  return new Date(position.slice(0, position.indexOf(",")));
}

/** The pages of one list as one read, dated by its first page. */
export function joinPages(pages: readonly ReadResult<ActivityPage>[]): ReadResult<ActivityList> | undefined {
  const [first] = pages;
  if (first === undefined) return undefined;
  if (first.data.outcome === ActivityOutcome.Rejected) return { ...first, data: first.data };
  const listed = pages.flatMap(({ data }) => (data.outcome === ActivityOutcome.Listed ? [data] : []));
  const last = listed.at(-1) ?? first.data;
  return {
    ...first,
    data: {
      outcome: ActivityOutcome.Listed,
      notices: noticesOf(listed),
      lines: listed.flatMap(({ lines }) => lines),
      more: last.next !== null,
      lookedBackTo: last.next !== null && last.lines.length === 0 ? timeOf(last.next) : null,
      unreadCount: first.data.unread_count,
      readThrough: first.data.read_through,
    },
  };
}
