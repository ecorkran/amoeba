import { hrefOf } from "../address/addresses";
import type { ActivityFilters } from "../address/filters";
import type { MemberName } from "../data/schemas";
import { cn } from "../look/cn";

/** All of the activity, for a link that sets one filter and has none to keep. */
export const NO_FILTERS: ActivityFilters = {};

interface FilterLinkProps {
  /** The filter a press sets. */
  set: ActivityFilters;
  /** The filters it keeps. */
  filters: ActivityFilters;
  className?: string;
  children: string;
}

/** A name that narrows the activity to what it names. */
export function FilterLink({ set, filters, className, children }: FilterLinkProps): React.JSX.Element {
  return (
    <a href={hrefOf({ kind: "activity", filters: { ...filters, ...set } })} className={cn("text-accent-text", className)}>
      {children}
    </a>
  );
}

/** A member by name. It filters by id, since another member may have the name by now (384). */
export function MemberLink({ member, filters }: { member: MemberName; filters: ActivityFilters }): React.JSX.Element {
  return (
    <FilterLink set={{ member: member.id }} filters={filters}>
      {member.name}
    </FilterLink>
  );
}
