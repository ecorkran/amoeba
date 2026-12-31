import { hrefOf, NEEDS_YOU } from "../address/addresses";
import { Card } from "../look/Card";
import { AnswerForm } from "./AnswerForm";
import { isKept, nameOf, useDrafts, type AskedQuestion, type Draft } from "./drafts";

/** The drafts that hold something, by {@link questionKey}. */
export function useKeptDrafts(): readonly (readonly [string, Draft])[] {
  return [...useDrafts().drafts].filter(([, draft]) => isKept(draft));
}

/** A question as it is remembered beside its draft, for when no read holds it. */
export function KeptHead({ question }: { question: AskedQuestion }): React.JSX.Element {
  return (
    <div className="flex flex-col gap-1">
      <span className="text-muted font-mono text-sm wrap-anywhere">{nameOf(question.subject)}</span>
      {question.text === null ? null : <p className="m-0 whitespace-pre-wrap wrap-anywhere">{question.text}</p>}
    </div>
  );
}

/**
 * Every draft that holds something, for while the page is signed out and reads nothing: the
 * text is not lost, and can be sent once another window has signed the browser in.
 */
export function KeptQuestions(): React.JSX.Element | null {
  const kept = useKeptDrafts();
  if (kept.length === 0) return null;
  return (
    <ul aria-label="Kept answers" className="m-0 flex list-none flex-col gap-3 p-0">
      {kept.map(([key, { question }]) => (
        <li key={key}>
          <Card className="flex flex-col gap-3">
            <KeptHead question={question} />
            <AnswerForm question={question} waits />
          </Card>
        </li>
      ))}
    </ul>
  );
}

/** Where to find the drafts that are not on screen. `shown` holds the keys of those that are. */
export function KeptElsewhere({ shown }: { shown: ReadonlySet<string> }): React.JSX.Element | null {
  const elsewhere = useKeptDrafts().some(([key]) => !shown.has(key));
  if (!elsewhere) return null;
  return (
    <p className="m-0 text-sm">
      An answer you have not sent or closed is kept on{" "}
      <a href={hrefOf(NEEDS_YOU)} className="text-accent-text">
        Needs you
      </a>
      .
    </p>
  );
}
