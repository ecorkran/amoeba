import type { BoardLayout } from "../board/layout";
import { filterQuery, parseFilters, type ActivityFilters } from "./filters";

/** What the page's address says to show. */
export type Address =
  | { kind: "board"; layout: BoardLayout }
  | { kind: "session"; sessionId: string }
  | { kind: "needs_you" }
  | { kind: "activity"; filters: ActivityFilters }
  /** One record of what happened, by its name: `<kind>:<id>`. */
  | { kind: "activity_record"; record: string }
  | { kind: "known" };
export type BoardAddress = Extract<Address, { kind: "board" }>;
export type ActivityAddress = Extract<Address, { kind: "activity" }>;

/**
 * One form of the part after `#`, and what it shows; `found` is what the pattern's group held.
 * `null` when that names nothing.
 */
interface AddressForm {
  pattern: RegExp;
  shows: (found: string) => Address | null;
}

export const BOARD_BY_PROGRAM: BoardAddress = { kind: "board", layout: "program" };
const BOARD_BY_STATE: BoardAddress = { kind: "board", layout: "state" };

export const NEEDS_YOU: Address = { kind: "needs_you" };
/** How Amoeba is set up. */
export const KNOWN: Address = { kind: "known" };
/** The whole list of what happened. */
export const ACTIVITY: ActivityAddress = { kind: "activity", filters: {} };

/** The record an address names. Its id is encoded there: a question's holds `@`, `:` and `+`. */
function recordAddress(encoded: string): Address | null {
  try {
    return { kind: "activity_record", record: decodeURIComponent(encoded) };
  } catch {
    // A `%` that starts no character: a mistyped address, which names nothing.
    return null;
  }
}

/** Every address of the page (382 D5). A new part of the page adds a line here and to {@link hrefOf}. */
export const ADDRESSES: readonly AddressForm[] = [
  { pattern: /^#?\/?$/, shows: () => BOARD_BY_PROGRAM },
  { pattern: /^#\/states\/?$/, shows: () => BOARD_BY_STATE },
  // The hub judges the id; the page only keeps anything but an id's characters out.
  { pattern: /^#\/session\/([0-9A-Za-z-]+)\/?$/, shows: (sessionId) => ({ kind: "session", sessionId }) },
  { pattern: /^#\/needs-you\/?$/, shows: () => NEEDS_YOU },
  {
    pattern: /^#\/activity\/?(?:\?(.*))?$/,
    shows: (query) => ({ kind: "activity", filters: parseFilters(query) }),
  },
  { pattern: /^#\/activity\/([^/?]+)$/, shows: recordAddress },
  { pattern: /^#\/known\/?$/, shows: () => KNOWN },
];

/** What `location.hash` says to show. Anything that is no address shows the board by program. */
export function parseAddress(hash: string): Address {
  for (const { pattern, shows } of ADDRESSES) {
    const match = pattern.exec(hash);
    const address = match === null ? null : shows(match[1] ?? "");
    if (address !== null) return address;
  }
  return BOARD_BY_PROGRAM;
}

/** The link to an address, for a plain `href`. */
export function hrefOf(address: Address): string {
  switch (address.kind) {
    case "board":
      return address.layout === "state" ? "#/states" : "#/";
    case "session":
      return `#/session/${address.sessionId}`;
    case "needs_you":
      return "#/needs-you";
    case "known":
      return "#/known";
    case "activity":
      return `#/activity${filterQuery(address.filters)}`;
    case "activity_record": {
      const colon = address.record.indexOf(":") + 1;
      return `#/activity/${address.record.slice(0, colon)}${encodeURIComponent(address.record.slice(colon))}`;
    }
  }
}
