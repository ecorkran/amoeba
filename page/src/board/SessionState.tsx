import type { ReportView } from "../data/schemas";
import { formatClock } from "../look/format-clock";
import { MarkerState, StateMarker } from "../look/StateMarker";
import { BoardState, boardStateOf } from "./layout";

/** The mark and the words of each state, on a card, over a column and on a session's page. */
export const STATE_LOOK: Record<BoardState, { state: MarkerState; text: string }> = {
  [BoardState.Waiting]: { state: MarkerState.Waiting, text: "waiting on you" },
  [BoardState.Working]: { state: MarkerState.Ok, text: "working" },
  [BoardState.Silent]: { state: MarkerState.Silent, text: "silent" },
  [BoardState.Idle]: { state: MarkerState.Idle, text: "idle" },
  [BoardState.NoReport]: { state: MarkerState.Unknown, text: "no report" },
};

/** Where a session stands, as a mark and words; a silent one says since when. */
export function SessionState({ report }: { report: ReportView | null }): React.JSX.Element {
  const { state, text } = STATE_LOOK[boardStateOf(report)];
  const since = report?.silent === true ? ` since ${formatClock(report.reported_at)}` : "";
  return <StateMarker state={state} text={text + since} />;
}
