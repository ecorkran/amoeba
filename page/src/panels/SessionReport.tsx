import { SessionState } from "../data/constants";
import type { ReportView } from "../data/schemas";
import { Age } from "../look/Age";
import { formatClock } from "../look/format-clock";
import { MarkerState, StateMarker } from "../look/StateMarker";

/** The words for a session that never reported. */
export const NO_REPORT_TEXT = "no report";

/** The mark and words of each state a session reports. */
const SHOWN_AS: Record<SessionState, { state: MarkerState; text: string }> = {
  [SessionState.Working]: { state: MarkerState.Ok, text: "working" },
  [SessionState.Waiting]: { state: MarkerState.Waiting, text: "waiting on you" },
  [SessionState.Idle]: { state: MarkerState.Idle, text: "idle" },
};

function ReportMarker({ report }: { report: ReportView }): React.JSX.Element {
  if (report.silent) {
    return <StateMarker state={MarkerState.Silent} text={`silent since ${formatClock(report.reported_at)}`} />;
  }
  return <StateMarker {...SHOWN_AS[report.state]} />;
}

/** What a session says it is doing: its state, its line and the report's age (381 UI Specifications). */
export function SessionReport({ report, hubNow }: { report: ReportView | null; hubNow: Date }): React.JSX.Element {
  if (report === null) return <StateMarker state={MarkerState.Unknown} text={NO_REPORT_TEXT} />;
  return (
    <>
      <ReportMarker report={report} />{" "}
      {report.line === null ? null : <span className="text-text">{report.line}</span>}{" "}
      <Age since={report.reported_at} hubNow={hubNow} after="ago" />
    </>
  );
}
