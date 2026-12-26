import type { BoardAddress } from "../address/addresses";
import { AnswerForm } from "../answer/AnswerForm";
import { KeptHead, useKeptDrafts } from "../answer/KeptQuestions";
import { NeedsYouKind, NeedsYouOutcome } from "../data/constants";
import type { NeedsYouEntry, NeedsYouView } from "../data/needs-you-schemas";
import type { ReadResult } from "../data/reads";
import { Card } from "../look/Card";
import { Section } from "../look/Section";
import { BackToBoard } from "../panels/BackToBoard";
import { Commands } from "./Commands";
import { EntryHead } from "./EntryHead";
import { ReportedMachines } from "./ReportedMachines";
import { rowsOf, type Row } from "./rows";

interface NeedsYouPageProps {
  /** Undefined before the first good read. */
  read: ReadResult<NeedsYouView> | undefined;
  /** Whether a read failed: then the notice above says why there is nothing here. */
  failed: boolean;
  board: BoardAddress;
}

/** An entry's commands; a question's, which its form stands for, are closed at first. */
function EntryCommands({ entry }: { entry: NeedsYouEntry }): React.JSX.Element {
  const commands = <Commands commands={entry.commands} runOn={entry.run_on} />;
  if (entry.kind !== NeedsYouKind.Question) return commands;
  return (
    <details>
      <summary className="text-muted cursor-pointer text-sm">From a terminal</summary>
      {commands}
    </details>
  );
}

function RowCard({ row, hubNow }: { row: Row; hubNow: Date }): React.JSX.Element {
  const { entry, asked } = row;
  // The form keeps its place among the card's children, so it is the same one, with its
  // focus, when the entry above it goes.
  return (
    <Card className="flex flex-col gap-3">
      {entry === null ? <KeptHead question={asked} /> : <EntryHead entry={entry} hubNow={hubNow} />}
      {asked === null ? null : <AnswerForm question={asked} waits={entry !== null} />}
      {entry === null ? null : <EntryCommands entry={entry} />}
    </Card>
  );
}

function Entries({ entries, hubNow }: { entries: readonly NeedsYouEntry[]; hubNow: Date }): React.JSX.Element {
  const rows = rowsOf(entries, useKeptDrafts());
  return (
    <>
      {entries.length === 0 ? <p className="m-0">Nothing needs you.</p> : null}
      <ul className="m-0 flex list-none flex-col gap-3 p-0 empty:hidden">
        {rows.map((row) => (
          <li key={row.key}>
            <RowCard row={row} hubNow={hubNow} />
          </li>
        ))}
      </ul>
    </>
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
