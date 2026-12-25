import type { Address, BoardAddress } from "./address/addresses";
import { useAddress, useLastBoard } from "./address/use-address";
import { DraftsProvider } from "./answer/drafts";
import { KeptQuestions } from "./answer/KeptQuestions";
import { Board } from "./board/Board";
import { NeedsYouPage } from "./needs-you/NeedsYouPage";
import { Header } from "./panels/Header";
import { MachinesPanel } from "./panels/MachinesPanel";
import { SigningInNotice, SignInNotice, TroubleNotice } from "./panels/Notice";
import type { PageState } from "./session/page-state";
import { usePage } from "./session/use-page";
import { SessionPage } from "./session/SessionPage";
import { useNow } from "./session/use-now";
import { cn } from "./look/cn";

/** How often "read Ns ago" counts up. */
const CLOCK_TICK_MS = 1000;

interface AppProps {
  /** The code from the link's fragment, already taken out of the address; `null` if none. */
  code: string | null;
  /** The hub's address as the page shows it; the browser's own by default. */
  address?: string;
}

interface ShownProps {
  shown: Address;
  /** The board to go back to, or the one that is shown. */
  board: BoardAddress;
  state: Extract<PageState, { kind: "live" }>;
}

/** What the address names: the board and the machines, one session, or what needs the PM. */
function Shown({ shown, board, state }: ShownProps): React.JSX.Element {
  const failed = state.trouble !== null;
  switch (shown.kind) {
    case "board":
      return (
        <>
          <Board read={state.sessions} layout={board.layout} />
          <MachinesPanel read={state.machines} />
        </>
      );
    case "session":
      return <SessionPage sessionId={shown.sessionId} read={state.session} failed={failed} board={board} />;
    case "needs_you":
      return <NeedsYouPage read={state.needsYou} failed={failed} board={board} />;
  }
}

/** The page: a header, then what its address names, or why there is nothing of it. */
export function App({ code, address = window.location.host }: AppProps): React.JSX.Element {
  const shown = useAddress();
  const board = useLastBoard(shown);
  const { state, lastReadAt } = usePage(code, shown);
  const now = useNow(CLOCK_TICK_MS);
  const dimmed = state.kind === "live" && state.trouble?.kind === "unreachable";
  return (
    <DraftsProvider>
      <main className="mx-auto flex max-w-6xl flex-col gap-6 p-4">
        <Header shown={shown} state={state} address={address} lastReadAt={lastReadAt} now={now} />
        {state.kind === "signing_in" ? <SigningInNotice /> : null}
        {state.kind === "needs_sign_in" ? (
          <>
            <SignInNotice reason={state.reason} />
            <KeptQuestions />
          </>
        ) : null}
        {state.kind === "live" ? (
          <>
            {state.trouble === null ? null : <TroubleNotice trouble={state.trouble} />}
            <div className={cn("flex flex-col gap-6", dimmed && "opacity-(--dimmed)")}>
              <Shown shown={shown} board={board} state={state} />
            </div>
          </>
        ) : null}
      </main>
    </DraftsProvider>
  );
}
