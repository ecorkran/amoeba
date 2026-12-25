import type { ReportView, SessionRow } from "../data/schemas";

/** The board's two arrangements (382 D6). */
export type BoardLayout = "program" | "state";

/**
 * Where a session stands on the board, in the board's order. The hub sorts the rows by the
 * same list (operations/list_sessions.py: BOARD_STATE_ORDER; tests/test_page_fixtures.py
 * reads this one and compares them).
 */
export const BoardState = {
  Waiting: "waiting",
  Working: "working",
  Silent: "silent",
  Idle: "idle",
  NoReport: "no_report",
} as const;
export type BoardState = (typeof BoardState)[keyof typeof BoardState];

const BOARD_STATE_ORDER: readonly BoardState[] = Object.values(BoardState);

/** The board's state of a session, from its newest report; `null` when it never reported. */
export function boardStateOf(report: ReportView | null): BoardState {
  if (report === null) return BoardState.NoReport;
  return report.silent ? BoardState.Silent : report.state;
}

/** A program's sessions, by machine. `program` is `null` for members in no program. */
export interface ProgramGroup {
  program: string | null;
  machines: { machine: string; sessions: SessionRow[] }[];
}

/** The sessions in one state. */
export interface StateColumn {
  state: BoardState;
  sessions: SessionRow[];
}

/**
 * Sessions by program, then machine, each by name. A member in two programs is under both;
 * members in no program come last. Within a machine the rows keep the order given.
 */
export function byProgram(rows: readonly SessionRow[]): ProgramGroup[] {
  const programs = new Map<string | null, Map<string, SessionRow[]>>();
  for (const row of rows) {
    for (const program of row.programs.length === 0 ? [null] : row.programs) {
      const machines = programs.get(program) ?? new Map<string, SessionRow[]>();
      machines.set(row.machine, [...(machines.get(row.machine) ?? []), row]);
      programs.set(program, machines);
    }
  }
  return [...programs.entries()]
    .sort(([first], [second]) => compareProgram(first, second))
    .map(([program, machines]) => ({
      program,
      machines: [...machines.entries()]
        .sort(([first], [second]) => first.localeCompare(second))
        .map(([machine, sessions]) => ({ machine, sessions })),
    }));
}

function compareProgram(first: string | null, second: string | null): number {
  if (first === null) return second === null ? 0 : 1;
  if (second === null) return -1;
  return first.localeCompare(second);
}

/** One column for each state in the board's order, empty ones too; each session is in one. */
export function byState(rows: readonly SessionRow[]): StateColumn[] {
  return BOARD_STATE_ORDER.map((state) => ({
    state,
    sessions: rows.filter((row) => boardStateOf(row.report) === state),
  }));
}
