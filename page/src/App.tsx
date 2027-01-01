import { ActivityPage } from "./activity/ActivityPage";
import { RecordPage } from "./activity/RecordPage";
import type { ActivityAddress, Address, BoardAddress } from "./address/addresses";
import { useAddress, useLastActivity, useLastBoard } from "./address/use-address";
import { DraftsProvider } from "./answer/drafts";
import { KeptQuestions } from "./answer/KeptQuestions";
import { Board } from "./board/Board";
import { KnownPage } from "./known/KnownPage";
import { MandateDraftsProvider } from "./mandates/mandate-drafts";
import { KeptMessages } from "./message/KeptMessages";
import { MessageDraftsProvider } from "./message/message-drafts";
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
  /** The activity to go back to from one of its records. */
  activity: ActivityAddress;
  state: Extract<PageState, { kind: "live" }>;
}

/** What the address names: the board and the machines, one session, what needs the PM, what happened, or how it is set up. */
function Shown({ shown, board, activity, state }: ShownProps): React.JSX.Element {
  const failed = state.trouble !== null;
  const { reads } = state;
  switch (shown.kind) {
    case "board":
      return (
        <>
          <Board read={reads.sessions.result} layout={board.layout} />
          <MachinesPanel read={reads.machines.result} />
        </>
      );
    case "session":
      return <SessionPage sessionId={shown.sessionId} read={reads.session.result} failed={failed} board={board} />;
    case "needs_you":
      return <NeedsYouPage read={reads.needsYou.result} mandates={reads.mandates.result} failed={failed} board={board} />;
    case "known":
      return <KnownPage reads={reads} failed={failed} board={board} />;
    case "activity":
      return <ActivityPage reads={reads} filters={shown.filters} failed={failed} board={board} />;
    case "activity_record":
      return (
        <RecordPage
          record={shown.record}
          read={reads.record.result}
          menus={reads.menus.result?.data}
          failed={failed}
          activity={activity}
        />
      );
  }
}

/** The page: a header, then what its address names, or why there is nothing of it. */
export function App({ code, address = window.location.host }: AppProps): React.JSX.Element {
  const shown = useAddress();
  const board = useLastBoard(shown);
  const activity = useLastActivity(shown);
  const { state, lastReadAt } = usePage(code, shown);
  const now = useNow(CLOCK_TICK_MS);
  const dimmed = state.kind === "live" && state.trouble?.kind === "unreachable";
  return (
    <DraftsProvider>
      <MessageDraftsProvider>
        <MandateDraftsProvider>
          <main className="mx-auto flex max-w-6xl flex-col gap-6 p-4">
            <Header shown={shown} state={state} address={address} lastReadAt={lastReadAt} now={now} />
            {state.kind === "signing_in" ? <SigningInNotice /> : null}
            {state.kind === "needs_sign_in" ? (
              <>
                <SignInNotice reason={state.reason} />
                <KeptQuestions />
                <KeptMessages />
              </>
            ) : null}
            {state.kind === "live" ? (
              <>
                {state.trouble === null ? null : <TroubleNotice trouble={state.trouble} />}
                <div className={cn("flex flex-col gap-6", dimmed && "opacity-(--dimmed)")}>
                  <Shown shown={shown} board={board} activity={activity} state={state} />
                </div>
              </>
            ) : null}
          </main>
        </MandateDraftsProvider>
      </MessageDraftsProvider>
    </DraftsProvider>
  );
}
