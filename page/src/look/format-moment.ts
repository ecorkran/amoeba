import { formatClock } from "./format-clock";

/** A moment as its time of day, with the date before it when that is not `hubNow`'s: `21 Dec, 08:12`. */
export function formatMoment(moment: Date, hubNow: Date): string {
  const clock = formatClock(moment);
  if (moment.toDateString() === hubNow.toDateString()) return clock;
  return `${moment.toLocaleDateString([], { day: "numeric", month: "short" })}, ${clock}`;
}
