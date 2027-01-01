import type { BoardAddress } from "../address/addresses";
import { AnswerForm } from "../answer/AnswerForm";
import { KeptHead, useKeptDrafts } from "../answer/KeptQuestions";
import { NeedsYouKind, NeedsYouOutcome, NeedsYouPart } from "../data/constants";
import type { MandatesView } from "../data/mandate-schemas";
import type { NeedsYouEntry, NeedsYouView } from "../data/needs-you-schemas";
import type { ReadResult } from "../data/reads";
import { Card } from "../look/Card";
import { Section } from "../look/Section";
import { CarryingOn } from "../mandates/CarryingOn";
import { useResendPlaces } from "../message/message-drafts";
import { SendAgain } from "../message/SendAgain";
import { BackToBoard } from "../panels/BackToBoard";
import { Commands } from "./Commands";
import { EntryHead } from "./EntryHead";
import { Measure } from "./Measure";
import { ReportedMachines } from "./ReportedMachines";
import { partsOf, rowsOf, type Row } from "./rows";
import { PART_WORDS } from "./words";

interface NeedsYouPageProps {
  /** Undefined before the first good read. */
  read: ReadResult<NeedsYouView> | undefined;
  /** What goes on without them, a read of its own. */
  mandates: ReadResult<MandatesView> | undefined;
  /** Whether a read failed: then the notice above says why there is nothing here. */
  failed: boolean;
  board: BoardAddress;
}

/**
 * An entry's commands; those of a question, which its form stands for, are closed at first. An
 * undelivered message's only opens this page, so it is not shown here.
 */
function EntryCommands({ entry }: { entry: NeedsYouEntry }): React.JSX.Element | null {
  if (entry.kind === NeedsYouKind.UndeliveredMessage) return null;
  const commands = <Commands commands={entry.commands} runOn={entry.run_on} />;
  if (entry.kind !== NeedsYouKind.Question && entry.kind !== NeedsYouKind.Case) return commands;
  return (
    <details>
      <summary className="text-muted cursor-pointer text-sm">From a terminal</summary>
      {commands}
    </details>
  );
}

function RowHead({ row, hubNow }: { row: Row; hubNow: Date }): React.JSX.Element {
  if (row.entry !== null) return <EntryHead entry={row.entry} hubNow={hubNow} />;
  if (row.asked !== null) return <KeptHead question={row.asked} />;
  return <p className="text-muted m-0 text-sm wrap-anywhere">Your message to {row.resend.member}</p>;
}

function RowCard({ row, hubNow }: { row: Row; hubNow: Date }): React.JSX.Element {
  const { entry, asked, resend } = row;
  const message = entry?.kind === NeedsYouKind.UndeliveredMessage ? entry.message : null;
  // The form keeps its place among the card's children, so it is the same one, with its
  // focus, when the entry above it goes.
  return (
    <Card className="flex flex-col gap-3">
      <RowHead row={row} hubNow={hubNow} />
      {asked === null ? null : <AnswerForm question={asked} waits={entry !== null} />}
      {resend === null ? null : <SendAgain place={resend} message={message} />}
      {entry === null ? null : <EntryCommands entry={entry} />}
    </Card>
  );
}

function Rows({ rows, hubNow }: { rows: readonly Row[]; hubNow: Date }): React.JSX.Element {
  return (
    <ul className="m-0 flex list-none flex-col gap-3 p-0">
      {rows.map((row) => (
        <li key={row.key}>
          <RowCard row={row} hubNow={hubNow} />
        </li>
      ))}
    </ul>
  );
}

function Entries({ entries, hubNow }: { entries: readonly NeedsYouEntry[]; hubNow: Date }): React.JSX.Element {
  const rows = rowsOf(entries, useKeptDrafts(), useResendPlaces());
  return (
    <>
      {entries.length === 0 ? <p className="m-0">Nothing needs you.</p> : null}
      {partsOf(rows).map(({ part, rows: listed }) =>
        part === NeedsYouPart.NoQuestion ? (
          <details key={part} className="flex flex-col gap-2">
            <summary className="cursor-pointer text-base font-semibold">
              {PART_WORDS[part]} ({listed.length})
            </summary>
            <Rows rows={listed} hubNow={hubNow} />
          </details>
        ) : (
          <Section key={part} title={PART_WORDS[part]} level={3}>
            <Rows rows={listed} hubNow={hubNow} />
          </Section>
        ),
      )}
    </>
  );
}

type BodyProps = Pick<NeedsYouPageProps, "mandates"> & { read: ReadResult<NeedsYouView> };

function Body({ read, mandates }: BodyProps): React.JSX.Element {
  const { data: view, hubTime } = read;
  if (view.outcome === NeedsYouOutcome.Rejected) return <p className="m-0">{view.problems.join(" ")}</p>;
  return (
    <>
      <Section title="Needs you">
        {view.notice === null ? null : <p className="text-muted m-0 text-sm">{view.notice}</p>}
        <Entries entries={view.entries} hubNow={hubTime} />
      </Section>
      {mandates === undefined ? null : <CarryingOn read={mandates} />}
      <Measure periods={view.measure} />
      <ReportedMachines machines={view.machines} hubNow={hubTime} />
    </>
  );
}

/** Everything that waits on the PM, on every machine, and what clears each (383 D1). */
export function NeedsYouPage({ read, mandates, failed, board }: NeedsYouPageProps): React.JSX.Element {
  return (
    <>
      <BackToBoard board={board} />
      {read !== undefined ? <Body read={read} mandates={mandates} /> : failed ? null : <p className="text-muted m-0">Reading…</p>}
    </>
  );
}
