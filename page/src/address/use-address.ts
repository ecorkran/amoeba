import { useMemo, useState, useSyncExternalStore } from "react";

import { parseAddress, type Address, type BoardAddress } from "./addresses";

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

/** The board the page last showed, for the link back to it; by program when it showed none. */
export function useLastBoard(address: Address): BoardAddress {
  const [board, setBoard] = useState<BoardAddress>({ kind: "board", layout: "program" });
  if (address.kind === "session") return board;
  if (address.layout !== board.layout) setBoard(address);
  return address;
}
