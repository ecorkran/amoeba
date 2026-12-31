import { sendAnswer, sendCarryStop, sendDismissal, type WriteOutcome } from "../data/writes";
import { Button } from "../look/Button";
import {
  blankDraft,
  isKept,
  isRefusedSince,
  isSettled,
  nameOf,
  questionKey,
  useDrafts,
  type AskedQuestion,
  type Draft,
} from "./drafts";
import { Outcome } from "./Outcome";
import { TextForm } from "./TextForm";
import { BEFORE_WORDS } from "./words";

interface AnswerFormProps {
  question: AskedQuestion;
  /** Whether the question still waits, as far as the page knows. */
  waits: boolean;
}

interface FieldsProps extends AnswerFormProps {
  draft: Draft;
  onSend: (written: Promise<WriteOutcome>) => void;
}

/** What Amoeba recommends for a case, whole, and the one press that answers with it. */
function Recommendation({ question, waits, draft, onSend }: FieldsProps): React.JSX.Element | null {
  const recommendation = question.held?.recommendation ?? null;
  if (recommendation === null) return null;
  return (
    <div className="flex flex-col items-start gap-2">
      <p className="m-0 whitespace-pre-wrap wrap-anywhere">
        <span className="text-muted">Amoeba recommends:</span> {recommendation}
      </p>
      {waits ? (
        <Button
          disabled={draft.sending}
          className="border-accent bg-accent-soft font-semibold"
          onClick={() => {
            onSend(sendAnswer(question.subject, { recommended: true }));
          }}
        >
          Do this
        </Button>
      ) : null}
    </div>
  );
}

/** Dismissing takes two presses: the first asks for the reason, which only a run's question needs. */
function Dismissal({ question, waits, draft, onSend }: FieldsProps): React.JSX.Element {
  const { change } = useDrafts();
  const { reason, dismissing, sending } = draft;
  const isCase = question.subject.kind === "case";
  return (
    <>
      {waits ? (
        <Button
          aria-expanded={dismissing}
          disabled={sending}
          className="self-start"
          onClick={() => {
            change(question, { dismissing: !dismissing, reason: "" });
          }}
        >
          {dismissing ? "Do not dismiss" : "Dismiss…"}
        </Button>
      ) : null}
      {dismissing ? (
        <TextForm
          label={isCase ? "Why it is closed without an answer (may be left blank)" : "Why it is closed without an answer"}
          text={reason}
          send={waits ? "Dismiss the question" : null}
          sending={sending}
          mayBeBlank={isCase}
          onText={(text) => {
            change(question, { reason: text });
          }}
          onSend={() => {
            onSend(sendDismissal(question.subject, reason));
          }}
        />
      ) : null}
    </>
  );
}

/** What a mandate's question has in the place of a dismissal: it ends the mandate, once the user says so twice. */
function StopCarryingOn({ question, waits, draft, onSend }: FieldsProps): React.JSX.Element | null {
  const { change } = useDrafts();
  const mandate = question.held?.mandate ?? null;
  const { dismissing: asking, sending } = draft;
  if (mandate === null || !waits) return null;
  return (
    <>
      <Button
        aria-expanded={asking}
        disabled={sending}
        className="self-start"
        onClick={() => {
          change(question, { dismissing: !asking });
        }}
      >
        {asking ? "Do not stop" : "Stop carrying on…"}
      </Button>
      {asking ? (
        <div className="flex flex-col items-start gap-2">
          <p className="m-0">
            Stop carrying on with {mandate.initiative}? A run that is under way goes on, and no next step is started.
          </p>
          <Button
            disabled={sending}
            className="border-accent bg-accent-soft font-semibold"
            onClick={() => {
              onSend(sendCarryStop(mandate.mandate));
            }}
          >
            Stop carrying on
          </Button>
        </div>
      ) : null}
    </>
  );
}

/** Everything that answers or closes a question that no write has settled. */
function Fields(props: FieldsProps): React.JSX.Element {
  const { question, waits, draft, onSend } = props;
  const { change } = useDrafts();
  return (
    <>
      <Recommendation {...props} />
      <TextForm
        label="Your answer"
        text={draft.answer}
        send={waits ? "Send answer" : null}
        sending={draft.sending}
        onText={(text) => {
          change(question, { answer: text });
        }}
        onSend={() => {
          onSend(sendAnswer(question.subject, { text: draft.answer }));
        }}
      />
      {waits && question.held !== null ? (
        <p className="text-muted m-0 text-sm">{BEFORE_WORDS[question.held.writing]}</p>
      ) : null}
      {(question.held?.mandate ?? null) === null ? <Dismissal {...props} /> : <StopCarryingOn {...props} />}
    </>
  );
}

/**
 * Answers or dismisses one question. What is typed, and what came of sending it, is the draft of
 * its run and pause or of its case, so a new read changes neither. A resume refused since has its
 * form back beside the outcome of the last write, which stays until it is closed.
 */
export function AnswerForm({ question, waits }: AnswerFormProps): React.JSX.Element | null {
  const { drafts, change, close } = useDrafts();
  const draft = drafts.get(questionKey(question)) ?? blankDraft(question);
  const { sending, outcome } = draft;
  const send = (written: Promise<WriteOutcome>): void => {
    change(question, { sending: true, sentSince: question.since, outcome: null });
    void written.then((came) => {
      const sent = isSettled({ outcome: came }) ? { answer: "", reason: "", dismissing: false } : {};
      change(question, { ...sent, sending: false, outcome: came });
    });
  };
  const refusedSince = isRefusedSince(draft, question);
  const settled = isSettled(draft) && !refusedSince;
  const closable = !sending && (settled || refusedSince || (!waits && isKept(draft)));
  return (
    <div role="group" aria-label={`Answer ${nameOf(question.subject)}`} className="flex flex-col gap-3">
      {outcome === null ? null : <Outcome outcome={outcome} />}
      {refusedSince && waits ? (
        <p className="text-warn-text m-0">The run has since refused to resume. You can answer it again.</p>
      ) : null}
      {waits || settled || sending ? null : (
        <p role="status" className="text-warn-text m-0">
          This question no longer waits on you. Your text stays here until you close it.
        </p>
      )}
      {settled ? null : <Fields question={question} waits={waits} draft={draft} onSend={send} />}
      {sending ? <p className="text-muted m-0 text-sm">Sending…</p> : null}
      {closable ? (
        <Button
          className="self-start"
          onClick={() => {
            // What is typed for the new refusal outlives the outcome of the last write.
            if (refusedSince && waits) change(question, { outcome: null });
            else close(question);
          }}
        >
          Close
        </Button>
      ) : null}
    </div>
  );
}
