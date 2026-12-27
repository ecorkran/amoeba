/** What the activity list can be narrowed by, each as `activity` takes it (384 API Contracts). */
export const FILTER_NAMES = ["program", "member", "machine", "kind"] as const;
export type FilterName = (typeof FILTER_NAMES)[number];

/** The filters that are set. The hub judges their values. */
export type ActivityFilters = Readonly<Partial<Record<FilterName, string>>>;

export function hasFilters(filters: ActivityFilters): boolean {
  return FILTER_NAMES.some((name) => filters[name] !== undefined);
}

/** The filters in what follows an address's `?`. An empty one, or any other key, is none. */
export function parseFilters(query: string): ActivityFilters {
  const given = new URLSearchParams(query);
  return Object.fromEntries(
    FILTER_NAMES.flatMap((name) => {
      const value = given.get(name) ?? "";
      return value === "" ? [] : [[name, value]];
    }),
  );
}

/** What follows the address, `?` included; empty with no filter. */
export function filterQuery(filters: ActivityFilters): string {
  const query = new URLSearchParams();
  for (const name of FILTER_NAMES) {
    const value = filters[name];
    if (value !== undefined) query.set(name, value);
  }
  const text = query.toString();
  return text === "" ? "" : `?${text}`;
}
