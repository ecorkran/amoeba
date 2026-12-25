import { hrefOf, NEEDS_YOU, type Address } from "../address/addresses";
import { formatAge } from "../look/format-age";
import { MarkerState, StateMarker } from "../look/StateMarker";
import type { PageState } from "../session/page-state";

/** The marker and its words for each state of the page. */
function markerOf(state: PageState): { state: MarkerState; text: string } {
  switch (state.kind) {
    case "signing_in":
      return { state: MarkerState.Down, text: "signing in" };
    case "needs_sign_in":
      return { state: MarkerState.Down, text: "signed out" };
    case "live":
      if (state.trouble === null) return { state: MarkerState.Ok, text: "live" };
      return state.trouble.kind === "unreachable"
        ? { state: MarkerState.Down, text: "cannot reach the hub" }
        : { state: MarkerState.Attention, text: "hub error" };
  }
}

interface HeaderProps {
  /** What the page shows, so the link to it says it is open. */
  shown: Address;
  state: PageState;
  /** The hub's address, as the browser shows it. */
  address: string;
  /** When the newest read arrived (`Date.now()`), or `null` before any. */
  lastReadAt: number | null;
  /** The browser's `Date.now()` now; only the length of time since a read comes from it. */
  now: number;
}

/** The page's header: the name, the hub's address, the link to what needs the PM, how long since a read, and the state. */
export function Header({ shown, state, address, lastReadAt, now }: HeaderProps): React.JSX.Element {
  const marker = markerOf(state);
  return (
    <header className="border-border flex flex-wrap items-baseline gap-x-6 gap-y-1 border-b pb-3">
      <h1 className="m-0 text-xl font-semibold">Amoeba</h1>
      <span className="text-muted font-mono text-sm">{address}</span>
      <a
        href={hrefOf(NEEDS_YOU)}
        aria-current={shown.kind === NEEDS_YOU.kind ? "page" : undefined}
        className="text-accent-text text-sm font-medium"
      >
        Needs you
      </a>
      <span className="ml-auto flex items-baseline gap-4 text-sm">
        {lastReadAt === null ? null : (
          <span className="text-muted">read {formatAge((now - lastReadAt) / 1000)} ago</span>
        )}
        <StateMarker state={marker.state} text={marker.text} />
      </span>
    </header>
  );
}
