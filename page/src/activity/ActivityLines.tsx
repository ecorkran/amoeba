import type { ActivityFilters } from "../address/filters";
import type { ActivityLineView } from "../data/activity-schemas";
import { formatDay } from "../look/format-day";
import { Section } from "../look/Section";
import { ActivityLine } from "./ActivityLine";

interface Day {
  /** `Date.toDateString()` of its lines, in the browser's time zone. */
  key: string;
  /** The time of its newest line. */
  at: Date;
  lines: ActivityLineView[];
}

/** The lines of each day, both newest first, as they came. */
function daysOf(lines: readonly ActivityLineView[]): Day[] {
  const days: Day[] = [];
  for (const line of lines) {
    const key = line.at.toDateString();
    const last = days.at(-1);
    if (last?.key === key) last.lines.push(line);
    else days.push({ key, at: line.at, lines: [line] });
  }
  return days;
}

interface ActivityLinesProps {
  lines: readonly ActivityLineView[];
  /** The hub's time, which says which day is today. */
  hubNow: Date;
  /** The filters that are set, which a press on a line adds to. */
  filters: ActivityFilters;
}

/** Lines under a heading for each day. */
export function ActivityLines({ lines, hubNow, filters }: ActivityLinesProps): React.JSX.Element {
  return (
    <>
      {daysOf(lines).map((day) => (
        <Section key={day.key} title={formatDay(day.at, hubNow)} level={3} list>
          {day.lines.map((line) => (
            <ActivityLine key={`${line.event} ${line.id}`} line={line} filters={filters} />
          ))}
        </Section>
      ))}
    </>
  );
}
