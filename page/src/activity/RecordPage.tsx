import { useEffect } from "react";

import { ACTIVITY, hrefOf, type ActivityAddress } from "../address/addresses";
import type { ActivityRecord, ActivityRecordView } from "../data/activity-schemas";
import { ActivityKind, ActivityOutcome, NO_SUCH_RECORD } from "../data/constants";
import type { Menus } from "../data/menus";
import type { ReadResult } from "../data/reads";
import { Section } from "../look/Section";
import { CaseRecord } from "./case-view";
import { KIND_NAMES } from "./events";
import { FilterLink, NO_FILTERS } from "./FilterLink";
import { MessageRecord, NoteRecord, RequestRecord } from "./message-views";
import { ReleaseRecord, ReportRecord, SaidRecordPart, StandingRecord, WakeRecord } from "./other-views";
import { AnswerRecord, QuestionRecord } from "./question-views";
import { Fact, Facts, Member, RecordContextProvider } from "./record-parts";

/** The one view that a record of its kind holds. */
function View({ record }: { record: ActivityRecord }): React.JSX.Element {
  switch (record.kind) {
    case ActivityKind.Request:
      return <RequestRecord request={record.request} />;
    case ActivityKind.Note:
      return <NoteRecord note={record.note} />;
    case ActivityKind.Question:
      return <QuestionRecord question={record.question} />;
    case ActivityKind.AmoebaAnswer:
    case ActivityKind.PmAnswer:
      return <AnswerRecord kind={record.kind} answer={record.answer} />;
    case ActivityKind.Standing:
      return <StandingRecord standing={record.standing} />;
    case ActivityKind.Release:
      return <ReleaseRecord release={record.release} />;
    case ActivityKind.Wake:
      return <WakeRecord wake={record.wake} />;
    case ActivityKind.Report:
      return <ReportRecord report={record.report} />;
    case ActivityKind.Said:
      return <SaidRecordPart said={record.said} />;
    case ActivityKind.Message:
      return <MessageRecord message={record.message} />;
    case ActivityKind.Case:
      return <CaseRecord shown={record.case} />;
  }
}

/** Its name, and whose it is, where and in which session, as its line has them. */
function Head({ record }: { record: ActivityRecord }): React.JSX.Element {
  const { machine, session } = record;
  // A message says whom it is from itself.
  const member = "request" in record || "note" in record ? null : record.member;
  return (
    <Facts>
      <Fact label="Record">
        <span className="font-mono">{`${record.kind}:${record.id}`}</span>
      </Fact>
      <Fact label="Member">{member === null ? null : <Member member={member} />}</Fact>
      <Fact label="Machine">
        {machine === null ? null : (
          <FilterLink set={{ machine }} filters={NO_FILTERS}>
            {machine}
          </FilterLink>
        )}
      </Fact>
      <Fact label="Session">
        {session === null ? null : (
          <a href={hrefOf({ kind: "session", sessionId: session })} className="text-accent-text">
            its page
          </a>
        )}
      </Fact>
    </Facts>
  );
}

interface BodyProps {
  read: ReadResult<ActivityRecordView>;
  /** The names of members by id; undefined until they were read. */
  menus: Menus | undefined;
}

function Body({ read: { data: view, hubTime }, menus }: BodyProps): React.JSX.Element {
  if (view.outcome === ActivityOutcome.Rejected) {
    return (
      <>
        <p className="m-0 wrap-anywhere">
          {view.rejection === NO_SUCH_RECORD ? "This record is no longer kept." : view.problems.join(" ")}
        </p>
        <a href={hrefOf(ACTIVITY)} className="text-accent-text">
          Everything that is kept
        </a>
      </>
    );
  }
  const { record, notice } = view;
  const names = new Map(menus?.names);
  // The hub names the record's own member even when no program has it any more.
  if (record.member !== null) names.set(record.member.id, record.member.name);
  return (
    <RecordContextProvider value={{ hubNow: hubTime, names }}>
      <Section title={KIND_NAMES[record.kind]}>
        {notice === null ? null : <p className="text-muted m-0 text-sm whitespace-pre-line">{notice}</p>}
        <Head record={record} />
        <View record={record} />
      </Section>
    </RecordContextProvider>
  );
}

interface RecordPageProps {
  /** The record's name, `<kind>:<id>`. */
  record: string;
  /** Undefined before the first good read of it. */
  read: ReadResult<ActivityRecordView> | undefined;
  menus: Menus | undefined;
  /** Whether a read failed: then the notice above says why there is nothing here. */
  failed: boolean;
  /** The activity as it was last narrowed. */
  activity: ActivityAddress;
}

/** One record of the activity in full (384 D5), and the way back to the list. */
export function RecordPage({ record, read, menus, failed, activity }: RecordPageProps): React.JSX.Element {
  // The address changes with no page load, so a list scrolled down would open this part-way.
  useEffect(() => {
    document.documentElement.scrollTop = 0;
  }, [record]);
  return (
    <>
      <nav aria-label="Back">
        <a href={hrefOf(activity)} className="text-accent-text">
          ‹ Activity
        </a>
      </nav>
      {read !== undefined ? (
        <Body read={read} menus={menus} />
      ) : failed ? null : (
        <p className="text-muted m-0">Reading…</p>
      )}
    </>
  );
}
