/** A day as a heading says it: `Today`, `Yesterday`, or its name and date, with the year when it is not `now`'s. */
export function formatDay(moment: Date, now: Date): string {
  const day = moment.toDateString();
  if (day === now.toDateString()) return "Today";
  const yesterday = new Date(now);
  yesterday.setDate(now.getDate() - 1);
  if (day === yesterday.toDateString()) return "Yesterday";
  const year = moment.getFullYear() === now.getFullYear() ? undefined : "numeric";
  return moment.toLocaleDateString([], { weekday: "long", day: "numeric", month: "long", year });
}
