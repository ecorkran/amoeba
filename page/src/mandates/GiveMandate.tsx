import { useId, type ReactNode, type SyntheticEvent } from "react";

import { ReportSource, SessionOutcome, StepPhase, WorkOrder, Writing } from "../data/constants";
import { giveMandate, type GiveOutcome } from "../data/mandate-writes";
import type { EndedSessionView, ShownSession } from "../data/session-schemas";
import { Button } from "../look/Button";
import { Section } from "../look/Section";
import { failureWords, WRITING_WORDS } from "../message/words";
import { BLANK_DRAFT, readPicks, useMandateDrafts, type MandateDraft, type Picks } from "./mandate-drafts";
import { sentenceOf } from "./words";

const MAY_BE_GIVEN =
  "It may have been given. If you are not sure, press Carry on again: what is picked here is given only once.";
const FIRST_STEP = "The first step follows at the end of the turn that reads it.";
const BEHIND = "This session runs another version of Amoeba. Upgrade its machine and restart it to carry on here.";
const ENDED = "This session has ended, so it cannot carry on with anything.";
const NO_HOOK =
  "No hook of Amoeba's reports for this session, so nothing would give it a step. Run amoeba init on its machine and restart it.";

const ORDERS = [
  { value: WorkOrder.Slices, text: "each slice end to end" },
  { value: WorkOrder.Phases, text: "all designs, all tasks, all builds" },
] as const;
const EXTENTS = [
  { value: StepPhase.Build, text: "the merge" },
  { value: StepPhase.Tasks, text: "the tasks" },
  { value: StepPhase.Design, text: "the design" },
] as const;
const INPUT = "border-border bg-page text-text box-border w-full min-w-0 rounded-md border p-2 font-sans text-base";

/** Why the session cannot carry on with anything, in words; null when it can. */
function heldBy(view: ShownSession | EndedSessionView): string | null {
  if (view.outcome === SessionOutcome.Ended) return ENDED;
  if (view.writing === Writing.Behind) return BEHIND;
  const hooked = view.reports.some(({ source }) => source === ReportSource.Hook);
  // Older reports may be a hook's, and then the hub knows better.
  return hooked || view.reports_more ? null : NO_HOOK;
}

interface ChoiceProps<V extends string> {
  legend: string;
  options: readonly { value: V; text: string }[];
  picked: V | null;
  onPick: (value: V) => void;
}

function Choice<V extends string>({ legend, options, picked, onPick }: ChoiceProps<V>): React.JSX.Element {
  const name = useId();
  return (
    <fieldset className="border-border m-0 flex min-w-0 flex-wrap gap-x-4 gap-y-1 rounded-md border p-2 text-sm">
      <legend className="px-1">{legend}</legend>
      {options.map(({ value, text }) => (
        <label key={value} className="flex items-baseline gap-2">
          <input
            type="radio"
            name={name}
            checked={picked === value}
            onChange={() => {
              onPick(value);
            }}
          />
          {text}
        </label>
      ))}
    </fieldset>
  );
}

function Field({ label, text, onText }: { label: string; text: string; onText: (text: string) => void }): React.JSX.Element {
  return (
    <label className="flex min-w-0 flex-1 basis-40 flex-col gap-1 text-sm">
      {label}
      <input
        type="text"
        value={text}
        autoComplete="off"
        className={INPUT}
        onChange={(event) => {
          onText(event.target.value);
        }}
      />
    </label>
  );
}

function Outcome({ outcome }: { outcome: GiveOutcome | null }): React.JSX.Element | null {
  if (outcome === null) return null;
  if (outcome.kind === "given") {
    return (
      <p role="status" className="m-0">
        Given as mandate {outcome.mandate}, with your words as said {outcome.said}.
      </p>
    );
  }
  return (
    <p role="alert" className="m-0 wrap-anywhere">
      {failureWords(outcome, MAY_BE_GIVEN)}
    </p>
  );
}

/** Whether the hub may hold a mandate of this press, `before` it or after. */
function isUnanswered(came: GiveOutcome, before: boolean): boolean {
  return came.kind === "unknown" || (came.kind === "signed_out" && before);
}

interface FormProps {
  session: string;
  draft: MandateDraft;
  /** Why it cannot be given now. It does not hold off a repeat, which the hub answers all the same. */
  held: string | null;
  children: ReactNode;
}

function Form({ session, draft, held, children }: FormProps): React.JSX.Element {
  const { pick, change } = useMandateDrafts();
  const { key, sending, unanswered, outcome } = draft;
  const { parts, problems } = readPicks(draft);
  const heldNow = unanswered ? null : held;
  const canGive = parts !== null && heldNow === null && !sending;
  const take = (picks: Partial<Picks>): void => {
    pick(session, picks);
  };
  const give = (event: SyntheticEvent): void => {
    event.preventDefault();
    if (!canGive) return;
    change(session, { sending: true, outcome: null });
    const { stops, ...others } = parts;
    void giveMandate({ session, ...others, stops: stops.map(({ slice }) => slice), key }).then((came) => {
      const emptied = came.kind === "given" ? BLANK_DRAFT : {};
      change(session, { ...emptied, sending: false, unanswered: isUnanswered(came, unanswered), outcome: came });
    });
  };
  return (
    <form aria-label="Carry on with an initiative" onSubmit={give} className="flex flex-col items-stretch gap-2">
      <fieldset disabled={sending} className="m-0 flex min-w-0 flex-col gap-2 border-0 p-0">
        <div className="flex flex-wrap gap-3">
          <Field
            label="Initiative"
            text={draft.initiative}
            onText={(initiative) => {
              take({ initiative });
            }}
          />
          <Field
            label="Stop before slices"
            text={draft.stops}
            onText={(stops) => {
              take({ stops });
            }}
          />
          <Field
            label="Last slice, if not all"
            text={draft.lastSlice}
            onText={(lastSlice) => {
              take({ lastSlice });
            }}
          />
        </div>
        <Choice
          legend="Order"
          options={ORDERS}
          picked={draft.order}
          onPick={(order) => {
            take({ order });
          }}
        />
        <Choice
          legend="As far as"
          options={EXTENTS}
          picked={draft.through}
          onPick={(through) => {
            take({ through });
          }}
        />
      </fieldset>
      {problems.map((problem) => (
        <p key={problem} className="text-warn-text m-0 text-sm wrap-anywhere">
          {problem}
        </p>
      ))}
      {parts === null ? null : (
        <p className="m-0 wrap-anywhere">
          <span className="text-muted">You say:</span> {sentenceOf(parts)}
        </p>
      )}
      {children}
      {heldNow === null ? null : (
        <p role="status" className="text-warn-text m-0">
          {heldNow}
        </p>
      )}
      <div className="flex flex-wrap items-baseline gap-3">
        <Button type="submit" disabled={!canGive} className="border-accent bg-accent-soft font-semibold">
          Carry on
        </Button>
        {sending ? <span className="text-muted text-sm">Sending…</span> : null}
      </div>
      <Outcome outcome={outcome} />
    </form>
  );
}

/**
 * The form of a session's page that tells it to carry on with an initiative (325 D3). One that
 * cannot has only the reason, unless something was picked before: that stays, with the button off.
 */
export function GiveMandate({ view }: { view: ShownSession | EndedSessionView }): React.JSX.Element | null {
  const { drafts } = useMandateDrafts();
  const ended = view.outcome === SessionOutcome.Ended;
  const session = ended ? view.ended.session_id : view.session.session_id;
  const draft = drafts.get(session);
  const held = heldBy(view);
  if (held !== null && draft === undefined) {
    if (ended) return null;
    return (
      <Section title="Carry on with an initiative" level={3}>
        <p className="text-warn-text m-0">{held}</p>
      </Section>
    );
  }
  return (
    <Section title="Carry on with an initiative" level={3}>
      <Form session={session} draft={draft ?? BLANK_DRAFT} held={held}>
        {held !== null || ended ? null : (
          <p className="text-muted m-0 text-sm">
            {WRITING_WORDS[view.writing]} {FIRST_STEP}
          </p>
        )}
      </Form>
    </Section>
  );
}
