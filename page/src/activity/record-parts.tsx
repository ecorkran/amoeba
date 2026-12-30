import { createContext, useContext, type ReactNode } from "react";

import { hrefOf } from "../address/addresses";
import type { MemberName } from "../data/schemas";
import { Moment } from "../look/Moment";
import { WholeText } from "../session/WordRow";
import type { Speaker } from "./events";
import { FilterLink, MemberLink, NO_FILTERS } from "./FilterLink";

/** What every part of a record needs beside the record. */
interface RecordContext {
  /** The hub's time at the read. */
  hubNow: Date;
  /** The names of the members that a record gives by id. */
  names: ReadonlyMap<string, string>;
}

const Context = createContext<RecordContext | null>(null);
export const RecordContextProvider = Context.Provider;

export function useRecordContext(): RecordContext {
  const context = useContext(Context);
  if (context === null) throw new Error("a part of a record is outside its page");
  return context;
}

/** The short facts of a record, each a label and what it says. */
export function Facts({ children }: { children: ReactNode }): React.JSX.Element {
  return <dl className="m-0 grid grid-cols-[minmax(8rem,auto)_1fr] gap-x-4 gap-y-1 text-sm">{children}</dl>;
}

interface FactProps {
  label: string;
  /** What it says; the fact is left out when there is nothing. */
  children: ReactNode;
}

export function Fact({ label, children }: FactProps): React.JSX.Element | null {
  if (children === null) return null;
  return (
    <>
      <dt className="text-muted">{label}</dt>
      <dd className="m-0 min-w-0 wrap-anywhere">{children}</dd>
    </>
  );
}

/** A fact that is a time, left out when it has not come. */
export function When({ label, at }: { label: string; at: Date | null }): React.JSX.Element | null {
  const { hubNow } = useRecordContext();
  return <Fact label={label}>{at === null ? null : <Moment at={at} hubNow={hubNow} />}</Fact>;
}

interface TextProps {
  label: string;
  /** Whose words it is; none for a file's, which no one says here. */
  speaker: Speaker | undefined;
  /** Whether the record itself holds only the start. */
  cut?: boolean;
  children: string | null;
}

/** One text of a record, whole, after whose words it is; left out when there is none. */
export function Text({ label, speaker, cut = false, children }: TextProps): React.JSX.Element | null {
  if (children === null || children === "") return null;
  return (
    <div className="flex flex-col gap-1">
      <p className="text-muted m-0 text-sm">
        <span className="font-semibold">{label}</span>
        {speaker === undefined ? null : ` (${speaker})`}
      </p>
      <WholeText text={children} cut={cut} />
    </div>
  );
}

/** A link to another record, by its name: `<kind>:<id>`. */
export function RecordLink({ record, children }: { record: string; children?: string }): React.JSX.Element {
  return (
    <a href={hrefOf({ kind: "activity_record", record })} className="text-accent-text">
      {children ?? record}
    </a>
  );
}

/** A member that a record gives by id, by its name when the page knows it. */
export function MemberById({ id }: { id: string }): React.JSX.Element {
  const { names } = useRecordContext();
  return <Member member={{ id, name: names.get(id) ?? id }} />;
}

/** A member of a record: a press lists what it did. */
export function Member({ member }: { member: MemberName }): React.JSX.Element {
  return <MemberLink member={member} filters={NO_FILTERS} />;
}

/** A program of a record: a press lists what happened in it. */
export function Program({ program }: { program: string }): React.JSX.Element {
  return (
    <>
      program{" "}
      <FilterLink set={{ program }} filters={NO_FILTERS}>
        {program}
      </FilterLink>
    </>
  );
}
