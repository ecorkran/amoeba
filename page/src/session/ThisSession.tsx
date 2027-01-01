import { STATE_LOOK } from "../board/SessionState";
import { ReportSource } from "../data/constants";
import type { EndedSessionView, ShownSession } from "../data/session-schemas";
import { ListRow } from "../look/ListRow";
import { Moment } from "../look/Moment";
import { Section } from "../look/Section";
import { StateMarker } from "../look/StateMarker";
import { GiveMandate } from "../mandates/GiveMandate";
import { MessageRow } from "../message/MessageRow";
import { WriteToSession } from "../message/WriteToSession";
import { OlderNotShown } from "./OlderNotShown";
import { WordRow } from "./WordRow";

interface PartProps {
  view: ShownSession | EndedSessionView;
  hubNow: Date;
}

function Reports({ view, hubNow }: PartProps): React.JSX.Element {
  const { reports } = view;
  return (
    <Section title="Reports" level={3}>
      {reports.length === 0 ? (
        <p className="text-muted m-0">No reports.</p>
      ) : (
        <ul className="m-0 flex list-none flex-col p-0">
          {/* A report has no id, and a row keeps no state, so its place is its key. */}
          {reports.map((report, place) => (
            <ListRow
              key={place}
              title={
                <>
                  <span className="text-muted mr-3 text-sm font-normal">
                    <Moment at={report.reported_at} hubNow={hubNow} />
                  </span>
                  <span className="text-sm">
                    <StateMarker {...STATE_LOOK[report.state]} />
                  </span>
                </>
              }
              detail={report.line}
              trailing={<span className="text-muted">{report.source}</span>}
            />
          ))}
        </ul>
      )}
      <OlderNotShown more={view.reports_more} />
    </Section>
  );
}

function NoWords({ view }: { view: PartProps["view"] }): React.JSX.Element {
  const hooked = view.reports.some((report) => report.source === ReportSource.Hook);
  return (
    <p className="text-muted m-0">
      No words of yours are on record from this session.
      {hooked ? null : " Its client has no Amoeba hooks, or they have not run."}
    </p>
  );
}

function Words({ view, hubNow }: PartProps): React.JSX.Element {
  return (
    <Section title="Your words" level={3}>
      {view.said_notice === null || view.words.length === 0 ? null : <p className="text-muted m-0 text-sm">{view.said_notice}</p>}
      {view.words.length === 0 ? (
        <NoWords view={view} />
      ) : (
        <ul className="m-0 flex list-none flex-col p-0">
          {view.words.map((word) => (
            <WordRow key={word.id} word={word} hubNow={hubNow} />
          ))}
        </ul>
      )}
      <OlderNotShown more={view.words_more} />
    </Section>
  );
}

/** What the user wrote to the session on this page, with the answers. */
function Messages({ view, hubNow }: PartProps): React.JSX.Element {
  return (
    <Section title="Your messages" level={3}>
      {view.messages.length === 0 ? (
        <p className="text-muted m-0">You have written nothing to this session.</p>
      ) : (
        <ul className="m-0 flex list-none flex-col p-0">
          {view.messages.map((message) => (
            <MessageRow key={message.id} message={message} hubNow={hubNow} />
          ))}
        </ul>
      )}
      <OlderNotShown more={view.messages_more} />
    </Section>
  );
}

/** What is the session's own: what the user writes to it, its reports, and their words from it. */
export function ThisSession(props: PartProps): React.JSX.Element {
  return (
    <Section title="This session">
      <WriteToSession view={props.view} />
      <GiveMandate view={props.view} />
      <Messages {...props} />
      <Reports {...props} />
      <Words {...props} />
    </Section>
  );
}
