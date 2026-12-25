import type { SessionRow } from "../data/schemas";

/** The mark of a session on another Amoeba version than the hub's, and what to do about it. */
export interface VersionDifference {
  mark: "behind" | "ahead";
  advice: string;
}

/**
 * How a session's version differs from the hub's, `null` when it does not (382 D7). The
 * row's `behind` is true for any other version, as in cli/render/machines.py: version_mark.
 */
export function versionDifferenceOf(session: SessionRow, hubDoorVersion: number): VersionDifference | null {
  if (!session.behind) return null;
  if (session.door_version > hubDoorVersion) return { mark: "ahead", advice: "Upgrade Amoeba on the hub." };
  return { mark: "behind", advice: `Upgrade Amoeba on ${session.machine}, then restart this session.` };
}
