const SECONDS_PER_MINUTE = 60;
const SECONDS_PER_HOUR = 3600;
const SECONDS_PER_DAY = 86_400;

/**
 * An age as one number and one unit: `12s`, `14m`, `2h`, `1d`. A negative span (a time a
 * little ahead of the hub's) reads as `0s`.
 */
export function formatAge(seconds: number): string {
  const whole = Math.max(0, Math.floor(seconds));
  if (whole < SECONDS_PER_MINUTE) return `${whole.toString()}s`;
  if (whole < SECONDS_PER_HOUR) return `${Math.floor(whole / SECONDS_PER_MINUTE).toString()}m`;
  if (whole < SECONDS_PER_DAY) return `${Math.floor(whole / SECONDS_PER_HOUR).toString()}h`;
  return `${Math.floor(whole / SECONDS_PER_DAY).toString()}d`;
}
