import type { ActivityRecord } from "../data/activity-schemas";
import { ActivityKind, DISMISSED } from "../data/constants";
import { Moment } from "../look/Moment";
import { plainWords, Speaker } from "./events";
import { Fact, Facts, RecordLink, Text, useRecordContext, When } from "./record-parts";

type Question = Extract<ActivityRecord, { kind: typeof ActivityKind.Question }>["question"];
type AnswerRecordView = Extract<ActivityRecord, { answer: unknown }>;
type Basis = NonNullable<AnswerRecordView["answer"]["based_on"]>;

/** The run and the pause a question was asked at. */
function Pause({ view }: { view: Pick<Question, "run_id" | "paused_at" | "slice_label"> }): React.JSX.Element {
  return (
    <>
      <Fact label="Run">
        <span className="font-mono">{view.run_id}</span>
      </Fact>
      <Fact label="Paused at">{view.paused_at}</Fact>
      <Fact label="Slice">{view.slice_label}</Fact>
    </>
  );
}

function OnRequest({ id }: { id: string | null }): React.JSX.Element {
  return <Fact label="On request">{id === null ? null : <RecordLink record={`request:${id}`} />}</Fact>;
}

export function QuestionRecord({ question }: { question: Question }): React.JSX.Element {
  const { waiting_reason: waiting, closed_reason: closed } = question;
  return (
    <>
      <Facts>
        <Fact label="State">{plainWords(question.state)}</Fact>
        <When label="Asked" at={question.asked_at} />
        <Pause view={question} />
        <OnRequest id={question.request_id} />
        <Fact label="Waits because">{waiting === null ? null : plainWords(waiting)}</Fact>
        <Fact label="Closed because">{closed === null ? null : plainWords(closed)}</Fact>
        <When label="Closed" at={question.closed_at} />
        <Fact label="Answers">
          {question.answers.length === 0 ? null : (
            <span className="flex flex-wrap gap-x-3">
              {question.answers.map((answer) => (
                <RecordLink key={answer} record={answer} />
              ))}
            </span>
          )}
        </Fact>
      </Facts>
      <Text label="Question" speaker={Speaker.Agent}>
        {question.question}
      </Text>
      <Text label="Why it was not answered" speaker={Speaker.Amoeba}>
        {question.waiting_detail}
      </Text>
      <Text label="Why it was closed" speaker={closed === DISMISSED ? Speaker.Pm : Speaker.Amoeba}>
        {question.closed_detail}
      </Text>
    </>
  );
}

/** What Amoeba's answer cited and how the check of it went, or why the question waited for the PM's. */
function BasedOn({ basis }: { basis: Basis }): React.JSX.Element {
  const { hubNow } = useRecordContext();
  if ("waiting_reason" in basis) {
    return (
      <Facts>
        <Fact label="Asked the PM because">{plainWords(basis.waiting_reason)}</Fact>
        <Fact label="In detail">{basis.waiting_detail}</Fact>
      </Facts>
    );
  }
  return (
    <Facts>
      {basis.cited.map(({ id, source, date }) => (
        <Fact key={id} label={`Cites ${id}`}>
          {source}, <Moment at={date} hubNow={hubNow} />
        </Fact>
      ))}
      <Fact label="Check">{basis.check_verdict}</Fact>
      <Fact label="Check's reason">{basis.check_reason}</Fact>
    </Facts>
  );
}

export function AnswerRecord({ kind, answer }: Pick<AnswerRecordView, "kind" | "answer">): React.JSX.Element {
  const { resume, prior_answer_seq: prior } = answer;
  return (
    <>
      <Facts>
        <When label="Answered" at={answer.recorded_at} />
        <Fact label="Through">{answer.via}</Fact>
        <Fact label="Answers">
          <RecordLink record={`${ActivityKind.Question}:${answer.run_id}@${answer.paused_at}`}>the question</RecordLink>
        </Fact>
        <Pause view={answer} />
        <OnRequest id={answer.request_id} />
        <Fact label="Replaces">{prior === null ? null : `answer ${prior.toString()}`}</Fact>
        <Fact label="Handed back">{resume.outcome === null ? "not handed back" : plainWords(resume.outcome)}</Fact>
        <When label="Handed back at" at={resume.at} />
        <Fact label="In detail">{resume.detail}</Fact>
        <When label="Retracted" at={answer.retracted_at} />
      </Facts>
      <Text label="Question" speaker={Speaker.Agent}>
        {answer.question}
      </Text>
      <Text label="Answer" speaker={kind === ActivityKind.PmAnswer ? Speaker.Pm : Speaker.Amoeba}>
        {answer.answer}
      </Text>
      <Text label="Why it was retracted" speaker={Speaker.Pm}>
        {answer.retract_reason}
      </Text>
      {answer.based_on === null ? null : <BasedOn basis={answer.based_on} />}
    </>
  );
}
