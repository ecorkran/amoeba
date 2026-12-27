import { useEffect } from "react";

import type { BoardAddress } from "../address/addresses";
import { KeptElsewhere } from "../answer/KeptQuestions";
import { NO_SUCH_SESSION, SessionOutcome } from "../data/constants";
import type { ReadResult } from "../data/reads";
import type { SessionView } from "../data/session-schemas";
import { BackToBoard } from "../panels/BackToBoard";
import { EndedHeader, RunningHeader } from "./SessionHeader";
import { ThisCheckout } from "./ThisCheckout";
import { ThisSession } from "./ThisSession";

interface SessionPageProps {
  sessionId: string;
  /** Undefined before the first good read of this session. */
  read: ReadResult<SessionView> | undefined;
  /** Whether a read failed: then the notice above says why there is nothing here. */
  failed: boolean;
  /** The board the page goes back to. */
  board: BoardAddress;
}

/** Of `ThisSession` in both of its places: a session that ends keeps the box being typed in. */
const THIS_SESSION_KEY = "this-session";
/** An ended session has no checkout, so no form is on its page. */
const NONE: ReadonlySet<string> = new Set();

function Notice({ text }: { text: string | null }): React.JSX.Element | null {
  return text === null ? null : <p className="text-muted m-0 text-sm">{text}</p>;
}

function Body({ read }: { read: ReadResult<SessionView> }): React.JSX.Element {
  const { data: view, hubTime } = read;
  switch (view.outcome) {
    case SessionOutcome.Rejected:
      return (
        <p className="m-0">
          {view.rejection === NO_SUCH_SESSION
            ? "No session with this id is running, and nothing of it is kept."
            : view.problems.join(" ")}
        </p>
      );
    case SessionOutcome.Ended:
      return (
        <>
          <EndedHeader view={view} hubNow={hubTime} />
          <Notice text={view.notice} />
          <KeptElsewhere shown={NONE} />
          <ThisSession key={THIS_SESSION_KEY} view={view} hubNow={hubTime} />
        </>
      );
    case SessionOutcome.Shown:
      return (
        <>
          <RunningHeader view={view} hubNow={hubTime} />
          <Notice text={view.notice} />
          <ThisSession key={THIS_SESSION_KEY} view={view} hubNow={hubTime} />
          <ThisCheckout view={view} hubNow={hubTime} />
        </>
      );
  }
}

/** One session's own page (382 D5), and the way back to the board, whatever came of it. */
export function SessionPage({ sessionId, read, failed, board }: SessionPageProps): React.JSX.Element {
  // The address changes with no page load, so a board scrolled down would open this part-way.
  useEffect(() => {
    document.documentElement.scrollTop = 0;
  }, [sessionId]);
  return (
    <>
      <BackToBoard board={board} />
      {read !== undefined ? <Body read={read} /> : failed ? null : <p className="text-muted m-0">Reading…</p>}
    </>
  );
}
