import type { BoardAddress } from "../address/addresses";
import { NeedsYouKind, NeedsYouOutcome } from "../data/constants";
import type { NeedsYouEntry, NeedsYouView } from "../data/needs-you-schemas";
import type { ReadResult } from "../data/reads";
import { Card } from "../look/Card";
import { Section } from "../look/Section";
import { BackToBoard } from "../panels/BackToBoard";
import { Commands } from "./Commands";
import { EntryHead } from "./EntryHead";
import { ReportedMachines } from "./ReportedMachines";

interface NeedsYouPageProps {
  /** Undefined before the first good read. */
  read: ReadResult<NeedsYouView> | undefined;
  /** Whether a read failed: then the notice above says why there is nothing here. */
  failed: boolean;
  board: BoardAddress;
}

/** What tells one entry from every other: its session, or its run and pause. */
function keyOf(entry: NeedsYouEntry): string {
  if (entry.kind === NeedsYouKind.Session) return entry.session.session_id;
  return JSON.stringify([entry.run.run_id, entry.run.paused_at]);
}

function Entries({ entries, hubNow }: { entries: readonly NeedsYouEntry[]; hubNow: Date }): React.JSX.Element {
  if (entries.length === 0) return <p className="m-0">Nothing needs you.</p>;
  return (
    <ul className="m-0 flex list-none flex-col gap-3 p-0">
      {entries.map((entry) => (
        <li key={keyOf(entry)}>
          <Card className="flex flex-col gap-3">
            <EntryHead entry={entry} hubNow={hubNow} />
            <Commands commands={entry.commands} runOn={entry.run_on} />
          </Card>
        </li>
      ))}
    </ul>
  );
}

function Body({ read }: { read: ReadResult<NeedsYouView> }): React.JSX.Element {
  const { data: view, hubTime } = read;
  if (view.outcome === NeedsYouOutcome.Rejected) return <p className="m-0">{view.problems.join(" ")}</p>;
  return (
    <>
      <Section title="Needs you">
        {view.notice === null ? null : <p className="text-muted m-0 text-sm">{view.notice}</p>}
        <Entries entries={view.entries} hubNow={hubTime} />
      </Section>
      <ReportedMachines machines={view.machines} hubNow={hubTime} />
    </>
  );
}

/** Everything that waits on the PM, on every machine, and what clears each (383 D1). */
export function NeedsYouPage({ read, failed, board }: NeedsYouPageProps): React.JSX.Element {
  return (
    <>
      <BackToBoard board={board} />
      {read !== undefined ? <Body read={read} /> : failed ? null : <p className="text-muted m-0">Reading…</p>}
    </>
  );
}
