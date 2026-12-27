/** A day in a few letters: `12 Dec`, with the year when it is not `now`'s: `30 Dec 2025`. */
export function formatDate(moment: Date, now: Date): string {
  const year = moment.getFullYear() === now.getFullYear() ? undefined : "numeric";
  return moment.toLocaleDateString([], { day: "numeric", month: "short", year });
}
