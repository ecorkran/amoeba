import type { SessionRow } from "../data/schemas";

/** A program's sessions, by machine. `program` is `null` for members in no program. */
export interface ProgramGroup {
  program: string | null;
  machines: { machine: string; sessions: SessionRow[] }[];
}

/**
 * Sessions grouped by program, then machine. A member in two programs is under both;
 * members in no program come last. Within a machine the hub's order (oldest first) stays.
 */
export function groupSessions(sessions: readonly SessionRow[]): ProgramGroup[] {
  const byProgram = new Map<string | null, Map<string, SessionRow[]>>();
  for (const session of sessions) {
    const programs = session.programs.length === 0 ? [null] : session.programs;
    for (const program of programs) {
      const machines = byProgram.get(program) ?? new Map<string, SessionRow[]>();
      machines.set(session.machine, [...(machines.get(session.machine) ?? []), session]);
      byProgram.set(program, machines);
    }
  }
  return [...byProgram.entries()]
    .sort(([first], [second]) => compareProgram(first, second))
    .map(([program, machines]) => ({
      program,
      machines: [...machines.entries()]
        .sort(([first], [second]) => first.localeCompare(second))
        .map(([machine, rows]) => ({ machine, sessions: rows })),
    }));
}

function compareProgram(first: string | null, second: string | null): number {
  if (first === null) return second === null ? 0 : 1;
  if (second === null) return -1;
  return first.localeCompare(second);
}
