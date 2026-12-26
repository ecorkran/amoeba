import type { BoardLayout } from "../board/layout";

/** What the page's address says to show. */
export type Address =
  | { kind: "board"; layout: BoardLayout }
  | { kind: "session"; sessionId: string }
  | { kind: "needs_you" };
export type BoardAddress = Extract<Address, { kind: "board" }>;

/** One form of the part after `#`, and what it shows; `found` is what the pattern's group held. */
interface AddressForm {
  pattern: RegExp;
  shows: (found: string) => Address;
}

const BOARD_BY_PROGRAM: BoardAddress = { kind: "board", layout: "program" };
const BOARD_BY_STATE: BoardAddress = { kind: "board", layout: "state" };

export const NEEDS_YOU: Address = { kind: "needs_you" };

/** Every address of the page (382 D5). A new part of the page adds a line here and to {@link hrefOf}. */
export const ADDRESSES: readonly AddressForm[] = [
  { pattern: /^#?\/?$/, shows: () => BOARD_BY_PROGRAM },
  { pattern: /^#\/states\/?$/, shows: () => BOARD_BY_STATE },
  // The hub judges the id; the page only keeps anything but an id's characters out.
  { pattern: /^#\/session\/([0-9A-Za-z-]+)\/?$/, shows: (sessionId) => ({ kind: "session", sessionId }) },
  { pattern: /^#\/needs-you\/?$/, shows: () => NEEDS_YOU },
];

/** What `location.hash` says to show. Anything that is no address shows the board by program. */
export function parseAddress(hash: string): Address {
  for (const { pattern, shows } of ADDRESSES) {
    const match = pattern.exec(hash);
    if (match !== null) return shows(match[1] ?? "");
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
  }
}
