import type { ActivityFilters, FilterName } from "../address/filters";
import { goTo } from "../address/use-address";
import type { ActivityLineView } from "../data/activity-schemas";
import { ActivityKind } from "../data/constants";
import type { Menus } from "../data/menus";
import type { ReadState } from "../data/reads";
import { KIND_NAMES } from "./events";

/** One entry of a menu: what the hub is asked for, and what it is called. */
interface Choice {
  value: string;
  name: string;
}

function named(values: readonly string[]): Choice[] {
  return values.map((value) => ({ value, name: value }));
}

const KIND_CHOICES: readonly Choice[] = Object.values(ActivityKind).map((kind) => ({
  value: kind,
  name: KIND_NAMES[kind],
}));

/** A member that no program has: its name, when a line gives it, and its id, as another may have the name. */
function unlisted(member: string, lines: readonly ActivityLineView[]): Choice {
  const found = lines.flatMap(({ member: from, to }) => [from, to]).find((each) => each?.id === member);
  return { value: member, name: found === undefined || found === null ? member : `${found.name} (${member})` };
}

/** The entry that sets no filter. */
const ANY = "";

interface MenuProps {
  label: string;
  filter: FilterName;
  filters: ActivityFilters;
  choices: readonly Choice[];
  /** How the filter that is set reads when it is not among the choices, as from an old link. */
  other?: (value: string) => Choice;
}

/** One filter as a menu. What it sets is in the address and nowhere else. */
function Menu({ label, filter, filters, choices, other }: MenuProps): React.JSX.Element {
  const value = filters[filter];
  const missing = value !== undefined && !choices.some((choice) => choice.value === value);
  const shown = missing ? [...choices, other?.(value) ?? { value, name: value }] : choices;
  return (
    <label className="flex min-w-0 items-baseline gap-2 text-sm">
      {label}
      <select
        value={value ?? ANY}
        onChange={({ target }) => {
          goTo({ kind: "activity", filters: { ...filters, [filter]: target.value === ANY ? undefined : target.value } });
        }}
        className="border-border bg-surface text-text min-w-0 rounded-md border px-2 py-1 font-sans text-base"
      >
        <option value={ANY}>Any</option>
        {shown.map((choice) => (
          <option key={choice.value} value={choice.value}>
            {choice.name}
          </option>
        ))}
      </select>
    </label>
  );
}

interface FiltersProps {
  filters: ActivityFilters;
  menus: ReadState<Menus>;
  /** The lines on screen, which name a member that no program has. */
  lines: readonly ActivityLineView[];
}

/** The four filters of the list, and why their entries are missing when they could not be read. */
export function Filters({ filters, menus, lines }: FiltersProps): React.JSX.Element {
  const held = menus.result?.data;
  const members = (held?.members ?? []).map(({ id, name }) => ({ value: id, name }));
  return (
    <div className="flex flex-col gap-2">
      <div className="flex flex-wrap gap-x-4 gap-y-2">
        <Menu label="Program" filter="program" filters={filters} choices={named(held?.programs ?? [])} />
        <Menu
          label="Member"
          filter="member"
          filters={filters}
          choices={members}
          other={(member) => unlisted(member, lines)}
        />
        <Menu label="Machine" filter="machine" filters={filters} choices={named(held?.machines ?? [])} />
        <Menu label="Kind" filter="kind" filters={filters} choices={KIND_CHOICES} />
      </div>
      {menus.error === null ? null : (
        <p role="status" className="text-warn-text m-0 text-sm wrap-anywhere">
          The programs, members and machines to choose from could not be read: {menus.error.message}
        </p>
      )}
    </div>
  );
}
