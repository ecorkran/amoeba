import { RulesState } from "../data/constants";
import type { DependencyRef, MembersView, RulesRow, RulesView } from "../data/known-schemas";
import type { MachinesView, ProgramsView } from "../data/schemas";

/** The replies the programs are shown from; the standing answers need no grouping. */
export interface SetupReplies {
  programs: ProgramsView;
  members: MembersView;
  machines: MachinesView;
  rules: RulesView;
}

export type CheckoutRow = Exclude<RulesRow, { state: typeof RulesState.NoCheckout }>;

/** One checkout of a member, and what is known of its rules files. */
export interface KnownCheckout {
  row: CheckoutRow;
  /** Whether `list machines` marks its machine as behind the hub. */
  behind: boolean;
}

/** One member a member depends on, by name. */
export interface KnownDependency {
  name: string;
  consumed: DependencyRef["consumed"];
}

export interface KnownMember {
  id: string;
  name: string;
  /** Only those of the program it is shown under. */
  dependencies: readonly KnownDependency[];
  /** On every machine; empty for a member with none. */
  checkouts: readonly KnownCheckout[];
}

export interface KnownProgram {
  program: string;
  /** Where its concept is, by the name of the member that holds it. */
  concept: { member: string; path: string } | null;
  members: readonly KnownMember[];
}

/** The rows of `list rules` by member; a member it lists has at least one. */
function rowsByMember({ rules }: RulesView): ReadonlyMap<string, readonly RulesRow[]> {
  const rows = new Map<string, RulesRow[]>();
  for (const row of rules) {
    const known = rows.get(row.member_id);
    if (known === undefined) rows.set(row.member_id, [row]);
    else known.push(row);
  }
  return rows;
}

/**
 * Each program with its members, and under each member its dependencies in that program
 * and its checkouts. The replies are read one by one, so a change between them can leave
 * one naming what another no longer has: that is left out until the next read.
 */
export function groupSetup({ programs, members, machines, rules }: SetupReplies): KnownProgram[] {
  const memberById = new Map(members.members.map((member) => [member.project_id, member]));
  const rows = rowsByMember(rules);
  const behind = new Set(machines.machines.flatMap((machine) => (machine.behind === true ? [machine.name] : [])));

  function memberIn(program: string, id: string): KnownMember[] {
    const member = memberById.get(id);
    const known = rows.get(id);
    if (member === undefined || known === undefined || !member.programs.includes(program)) return [];
    return [
      {
        id,
        name: member.name,
        dependencies: member.depends_on.flatMap((dependency) => {
          const provider = memberById.get(dependency.provider);
          if (dependency.program !== program || provider === undefined) return [];
          return [{ name: provider.name, consumed: dependency.consumed }];
        }),
        checkouts: known.flatMap((row) =>
          row.state === RulesState.NoCheckout ? [] : [{ row, behind: behind.has(row.machine) }],
        ),
      },
    ];
  }

  return programs.programs.map(({ program, concept, members: ids, names }) => ({
    program,
    concept:
      concept === null
        ? null
        : { member: names[concept.member] ?? `(no name for ${concept.member})`, path: concept.path },
    members: ids.flatMap((id) => memberIn(program, id)),
  }));
}
