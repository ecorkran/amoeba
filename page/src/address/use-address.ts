import { useMemo, useState, useSyncExternalStore } from "react";

import {
  ACTIVITY,
  BOARD_BY_PROGRAM,
  hrefOf,
  parseAddress,
  type ActivityAddress,
  type Address,
  type BoardAddress,
} from "./addresses";

function onHashChange(notify: () => void): () => void {
  window.addEventListener("hashchange", notify);
  return () => {
    window.removeEventListener("hashchange", notify);
  };
}

function currentHash(): string {
  return window.location.hash;
}

/**
 * What the page's address says to show, followed as it changes. Links are plain `href`s,
 * so the browser's back button and a reload keep what is open (382 D5).
 */
export function useAddress(): Address {
  const hash = useSyncExternalStore(onHashChange, currentHash);
  return useMemo(() => parseAddress(hash), [hash]);
}

/** Go to an address from a button or a menu, as a link does: the back button returns. */
export function goTo(address: Address): void {
  window.location.hash = hrefOf(address);
}

/** The last address of `first`'s kind that the page showed; `first` when it showed none. */
function useLast<A extends Address>(address: Address, first: A): A {
  const [last, setLast] = useState(first);
  if (address.kind !== first.kind) return last;
  const current = address as A; // an address's kind says which one it is
  if (hrefOf(current) !== hrefOf(last)) setLast(current);
  return current;
}

/** The board the page last showed, for the link back to it; by program when it showed none. */
export function useLastBoard(address: Address): BoardAddress {
  return useLast(address, BOARD_BY_PROGRAM);
}

/** The activity as it was last narrowed, for the link back from a record; all of it at first. */
export function useLastActivity(address: Address): ActivityAddress {
  return useLast(address, ACTIVITY);
}
