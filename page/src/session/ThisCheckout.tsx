import { AnswerForm } from "../answer/AnswerForm";
import { questionKey, type AskedQuestion } from "../answer/drafts";
import { KeptElsewhere, useKeptDrafts } from "../answer/KeptQuestions";
import { AnsweredBy, NeedsYouKind, NeedsYouPart, QuestionState, Stalls } from "../data/constants";
import type { SessionQuestion, ShownSession } from "../data/session-schemas";
import { Age } from "../look/Age";
import { formatAge } from "../look/format-age";
import { ListRow } from "../look/ListRow";
import { Section } from "../look/Section";
import { OlderNotShown } from "./OlderNotShown";

/** The words of each state, as in cli/render/session.py: QUESTION_WORDS. */
const QUESTION_WORDS: Record<QuestionState, string> = {
  [QuestionState.Claimed]: "being answered",
  [QuestionState.WaitingOnPm]: "waiting on you",
  [QuestionState.WaitingOnRequest]: "waiting on a request",
  [QuestionState.Answered]: "answered",
  [QuestionState.Closed]: "closed",
};

const ANSWERERS: Record<AnsweredBy, string> = {
  [AnsweredBy.Pm]: "You answered:",
  [AnsweredBy.Answerer]: "The answerer answered:",
};

interface PartProps {
  view: ShownSession;
  hubNow: Date;
}

function askedOf(question: SessionQuestion): AskedQuestion {
  return {
    subject: { kind: "pause", runId: question.run_id, pausedAt: question.paused_at },
    kind: NeedsYouKind.Question,
    part: NeedsYouPart.Decide,
    stalls: Stalls.Run,
    since: question.updated_at,
    text: question.question,
    held: null,
  };
}

interface QuestionRowProps {
  question: SessionQuestion;
  /** Whether its form is shown: it waits, or what was typed for it here is still kept. */
  withForm: boolean;
  hubNow: Date;
}

function QuestionRow({ question, withForm, hubNow }: QuestionRowProps): React.JSX.Element {
  const waits = question.state === QuestionState.WaitingOnPm;
  return (
    <li className="flex flex-col gap-1 py-2">
      <span className="text-muted flex flex-wrap gap-x-3 text-sm wrap-anywhere">
        <span className={waits ? "text-warn-text font-semibold" : undefined}>{QUESTION_WORDS[question.state]}</span>
        <Age since={question.updated_at} hubNow={hubNow} after="ago" />
        <span className="font-mono">{question.run_id}</span>
        {question.slice_label === null ? null : <span>{question.slice_label}</span>}
      </span>
      <span className="whitespace-pre-wrap wrap-anywhere">{question.question}</span>
      {question.answer === null || question.answered_by === null ? null : (
        <span className="whitespace-pre-wrap wrap-anywhere">
          <span className="text-muted">{ANSWERERS[question.answered_by]}</span> {question.answer}
        </span>
      )}
      {withForm ? <AnswerForm question={askedOf(question)} waits={waits} /> : null}
    </li>
  );
}

function Questions({ view, hubNow }: PartProps): React.JSX.Element {
  const { questions } = view;
  // A refused resume is answered on Needs you: this list cannot tell it from an answer that took.
  const kept = useKeptDrafts().flatMap(([key, { question }]) => (question.kind === NeedsYouKind.Question ? [key] : []));
  const withForm = new Set(
    questions
      .filter((question) => question.state === QuestionState.WaitingOnPm || kept.includes(questionKey(askedOf(question))))
      .map((question) => questionKey(askedOf(question))),
  );
  return (
    <Section title="Questions" level={3}>
      {questions.length === 0 ? (
        <p className="text-muted m-0">No questions.</p>
      ) : (
        <ul className="m-0 flex list-none flex-col p-0">
          {questions.map((question) => (
            <QuestionRow
              key={questionKey(askedOf(question))}
              question={question}
              withForm={withForm.has(questionKey(askedOf(question)))}
              hubNow={hubNow}
            />
          ))}
        </ul>
      )}
      <OlderNotShown more={view.questions_more} />
      <KeptElsewhere shown={withForm} />
    </Section>
  );
}

function RunList({ view }: { view: ShownSession }): React.JSX.Element {
  if (view.runs_problem !== null) {
    return <p className="text-muted m-0 wrap-anywhere">The report cannot be read: {view.runs_problem}</p>;
  }
  if (view.runs.length === 0) return <p className="text-muted m-0">No runs that are not completed.</p>;
  return (
    <ul className="m-0 flex list-none flex-col p-0">
      {view.runs.map((run) => (
        <ListRow
          key={run.run_id}
          title={<span className="font-mono text-sm wrap-anywhere">{run.run_id}</span>}
          detail={run.pipeline}
          trailing={run.status}
        />
      ))}
    </ul>
  );
}

/** The checkout's runs as the session's machine last reported them, whichever browser asks. */
function Runs({ view, hubNow }: PartProps): React.JSX.Element {
  const { machine } = view.session;
  const reportedAt = view.runs_reported_at;
  if (reportedAt === null) {
    return (
      <Section title="Runs" level={3}>
        <p className="text-muted m-0">
          {machine} has not reported its runs. <code className="font-mono">amoeba status</code> there reports them.
        </p>
      </Section>
    );
  }
  const age = formatAge((hubNow.getTime() - reportedAt.getTime()) / 1000);
  return (
    <Section title={`Runs, as ${machine} reported ${age} ago`} level={3}>
      <RunList view={view} />
    </Section>
  );
}

/** What two sessions in one checkout share: its questions and its runs (382 D3). */
export function ThisCheckout(props: PartProps): React.JSX.Element {
  return (
    <Section title="From this checkout">
      <Questions {...props} />
      <Runs {...props} />
    </Section>
  );
}
