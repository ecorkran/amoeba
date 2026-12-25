import { useAddress, useLastBoard } from "./address/use-address";
import { Board } from "./board/Board";
import { Header } from "./panels/Header";
import { MachinesPanel } from "./panels/MachinesPanel";
import { SigningInNotice, SignInNotice, TroubleNotice } from "./panels/Notice";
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

/** The page: a header, then the board and the machines or one session, or why there is neither. */
export function App({ code, address = window.location.host }: AppProps): React.JSX.Element {
  const shown = useAddress();
  const board = useLastBoard(shown);
  const sessionId = shown.kind === "session" ? shown.sessionId : null;
  const { state, lastReadAt } = usePage(code, sessionId);
  const now = useNow(CLOCK_TICK_MS);
  const dimmed = state.kind === "live" && state.trouble?.kind === "unreachable";
  return (
    <main className="mx-auto flex max-w-6xl flex-col gap-6 p-4">
      <Header state={state} address={address} lastReadAt={lastReadAt} now={now} />
      {state.kind === "signing_in" ? <SigningInNotice /> : null}
      {state.kind === "needs_sign_in" ? <SignInNotice reason={state.reason} /> : null}
      {state.kind === "live" ? (
        <>
          {state.trouble === null ? null : <TroubleNotice trouble={state.trouble} />}
          <div className={cn("flex flex-col gap-6", dimmed && "opacity-(--dimmed)")}>
            {sessionId === null ? (
              <>
                <Board read={state.sessions} layout={board.layout} />
                <MachinesPanel read={state.machines} />
              </>
            ) : (
              <SessionPage
                sessionId={sessionId}
                read={state.session}
                failed={state.trouble !== null}
                board={board}
              />
            )}
          </div>
        </>
      ) : null}
    </main>
  );
}
