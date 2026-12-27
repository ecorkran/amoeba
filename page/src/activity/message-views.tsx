import type { ActivityRecord, AttachedSaid } from "../data/activity-schemas";
import type { ActivityKind } from "../data/constants";
import { plainWords, Speaker } from "./events";
import { Fact, Facts, MemberById, Program, RecordLink, Text, When } from "./record-parts";

type Request = Extract<ActivityRecord, { kind: typeof ActivityKind.Request }>["request"];
type Message = Extract<ActivityRecord, { kind: typeof ActivityKind.Message }>["message"];
type Note = Extract<ActivityRecord, { kind: typeof ActivityKind.Note }>["note"];

/** The user's words a message names, after the text before them, or that they are gone. */
function Attached({ said }: { said: AttachedSaid | null }): React.JSX.Element | null {
  if (said === null) return null;
  const { number, record } = said;
  if (record === null) {
    return <p className="text-muted m-0">It names the PM's words number {number}, which are no longer kept.</p>;
  }
  return (
    <>
      <p className="m-0">
        It names <RecordLink record={`said:${number.toString()}`}>{`the PM's words number ${number.toString()}`}</RecordLink>.
      </p>
      <Text label="Before those words" speaker={Speaker.Agent} cut={record.question_cut}>
        {record.question}
      </Text>
      <Text label="Those words" speaker={Speaker.Pm} cut={record.text_cut}>
        {record.text}
      </Text>
    </>
  );
}

export function RequestRecord({ request }: { request: Request }): React.JSX.Element {
  return (
    <>
      <Facts>
        <Fact label="From">
          <MemberById id={request.from_member} />
        </Fact>
        <Fact label="To">
          <MemberById id={request.to_member} />
        </Fact>
        <Fact label="State">{plainWords(request.state)}</Fact>
        <When label="In that state since" at={request.state_changed_at} />
        <When label="Sent" at={request.created_at} />
        <When label="Accepted" at={request.accepted_at} />
        <When label="Expires" at={request.expires_at} />
        <Fact label="Part of">
          {request.parent_id === null ? null : <RecordLink record={`request:${request.parent_id}`} />}
        </Fact>
        <Fact label="Commit">{request.result_commit}</Fact>
        <Fact label="Version">{request.result_version}</Fact>
      </Facts>
      <Text label="Subject" speaker={Speaker.Agent}>
        {request.subject}
      </Text>
      <Text label="Body" speaker={Speaker.Agent}>
        {request.body}
      </Text>
      <Attached said={request.said} />
      <Text label="Result" speaker={Speaker.Agent}>
        {request.result}
      </Text>
      <Text label="Reason" speaker={Speaker.Agent}>
        {request.reason}
      </Text>
    </>
  );
}

/** What the user wrote to a session on the page: the words, what they answer and the reply. */
export function MessageRecord({ message }: { message: Message }): React.JSX.Element {
  return (
    <>
      <Facts>
        <Fact label="State">{plainWords(message.state)}</Fact>
        <When label="In that state since" at={message.state_changed_at} />
        <Fact label="Reason">{message.reason}</Fact>
        <When label="Sent" at={message.created_at} />
        <When label="Expires" at={message.expires_at} />
      </Facts>
      <Text label="It answers" speaker={Speaker.Agent}>
        {message.question}
      </Text>
      <Text label="Words" speaker={Speaker.Pm}>
        {message.text}
      </Text>
      <Text label="Answer" speaker={Speaker.Agent}>
        {message.reply}
      </Text>
    </>
  );
}

export function NoteRecord({ note }: { note: Note }): React.JSX.Element {
  return (
    <>
      <Facts>
        <Fact label="From">
          <MemberById id={note.from_member} />
        </Fact>
        <Fact label="To">
          {note.to_member !== null ? (
            <MemberById id={note.to_member} />
          ) : note.to_program !== null ? (
            <Program program={note.to_program} />
          ) : null}
        </Fact>
        <When label="Sent" at={note.created_at} />
      </Facts>
      <Text label="Subject" speaker={Speaker.Agent}>
        {note.subject}
      </Text>
      <Text label="Body" speaker={Speaker.Agent}>
        {note.body}
      </Text>
      <Attached said={note.said} />
    </>
  );
}
