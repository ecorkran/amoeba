/** A moment as the hour and minute on the wall of the browser's machine: `08:12`. */
export function formatClock(moment: Date): string {
  return moment.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
}
