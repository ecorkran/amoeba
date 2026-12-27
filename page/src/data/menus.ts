import type { MachinesView, MemberName, ProgramsView } from "./schemas";

/** What the activity's menus offer, and the names of the members a record gives by id. */
export interface Menus {
  programs: readonly string[];
  /** The active members of every program, each once, by name. */
  members: readonly MemberName[];
  machines: readonly string[];
  /** The name of every id the programs name, members or not. */
  names: ReadonlyMap<string, string>;
}

/** The menus from `list programs` and `list machines`. */
export function menusOf({ programs }: ProgramsView, { machines }: MachinesView): Menus {
  const names = new Map(programs.flatMap((program) => Object.entries(program.names)));
  const active = new Set(programs.flatMap(({ members }) => members));
  return {
    programs: programs.map(({ program }) => program),
    members: [...active]
      .map((id) => ({ id, name: names.get(id) ?? id }))
      .sort((one, other) => one.name.localeCompare(other.name)),
    machines: machines.map(({ name }) => name),
    names,
  };
}
