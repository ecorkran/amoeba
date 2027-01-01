import { useState } from "react";

import { hrefOf } from "../address/addresses";
import { Outcome } from "../answer/Outcome";
import type { Mandate, MandatesView } from "../data/mandate-schemas";
import type { ReadResult } from "../data/reads";
import { sendCarryStop, type WriteOutcome } from "../data/writes";
import { Age } from "../look/Age";
import { Card } from "../look/Card";
import { Section } from "../look/Section";
import { StopCarrying } from "./StopCarrying";
import { DECISIONS_OFF, NO_STEP, NOT_RUNNING, NOTHING_CARRIED, partsWords, STEP_WORDS, stepWords } from "./words";

interface RowProps {
  mandate: Mandate;
  hubNow: Date;
}

/** The step given last, and how many are left: `build of 326 given 41m ago · 8 steps left`. */
function Progress({ mandate, hubNow }: RowProps): React.JSX.Element {
  const { step, steps_left: left } = mandate;
  return (
    <p className="m-0 wrap-anywhere">
      {step === null ? (
        NO_STEP
      ) : (
        <>
          {stepWords(step.slice, step.phase)} {STEP_WORDS[step.state]}{" "}
          <Age since={step.ended_at ?? step.claimed_at} hubNow={hubNow} after="ago" />
        </>
      )}
      {left === null ? null : ` · ${left.toString()} ${left === 1 ? "step" : "steps"} left`}
    </p>
  );
}

/** Why it goes on no further, with the way to its question, which is an entry of "Needs you". */
function Hold({ mandate, hubNow }: RowProps): React.JSX.Element | null {
  const { hold, state_changed_at: since } = mandate;
  if (hold === null) return null;
  return (
    <p className="m-0 wrap-anywhere">
      <span className="text-warn-text font-semibold">
        <Age since={since} hubNow={hubNow} before="held" after="ago" />
      </span>
      : {hold.question}{" "}
      <a href={hrefOf({ kind: "activity_record", record: `case:${hold.case.toString()}` })} className="text-accent-text">
        case {hold.case}
      </a>
    </p>
  );
}

/** What the user told the session, as it was understood and as they said it. */
function Told({ mandate }: { mandate: Mandate }): React.JSX.Element {
  const { parts, said, words } = mandate;
  return (
    <div className="text-muted text-sm wrap-anywhere">
      <p className="m-0">{partsWords(parts)}</p>
      {parts.conditions.map((condition) => (
        <p key={condition} className="m-0">
          they also said: {condition}
        </p>
      ))}
      <p className="m-0 whitespace-pre-wrap">
        “{words}” said {said.join(", ")}
      </p>
    </div>
  );
}

function MandateCard({ mandate, hubNow, onStop }: RowProps & { onStop: (came: WriteOutcome) => void }): React.JSX.Element {
  const { parts, member, machine, session_lives: lives } = mandate;
  const [asking, setAsking] = useState(false);
  const [sending, setSending] = useState(false);
  const stop = (): void => {
    setSending(true);
    void sendCarryStop(mandate.mandate).then((came) => {
      setSending(false);
      setAsking(false);
      onStop(came);
    });
  };
  const name = `${parts.initiative.toString()} · ${member.name} · on ${machine}`;
  return (
    <Card className="flex flex-col gap-2">
      <div role="group" aria-label={name} className="flex flex-col gap-2">
        <p className="m-0 font-semibold wrap-anywhere">{name}</p>
        <Hold mandate={mandate} hubNow={hubNow} />
        <Progress mandate={mandate} hubNow={hubNow} />
        {lives === false ? <p className="text-warn-text m-0">{NOT_RUNNING}</p> : null}
        <Told mandate={mandate} />
        <StopCarrying
          initiative={parts.initiative}
          label="Stop…"
          asking={asking}
          sending={sending}
          onAsk={setAsking}
          onStop={stop}
        />
      </div>
    </Card>
  );
}

/** What came of the last press of each mandate. It stays once the next read has the mandate no more. */
function Stopped({ outcomes }: { outcomes: ReadonlyMap<number, { initiative: number; came: WriteOutcome }> }): React.JSX.Element {
  return (
    <>
      {[...outcomes].map(([mandate, { initiative, came }]) => (
        <div key={mandate} className="flex flex-wrap items-baseline gap-2">
          <span className="font-semibold">{initiative}:</span>
          <Outcome outcome={came} />
        </div>
      ))}
    </>
  );
}

/** The initiatives that sessions carry on with, which wait for nothing but what "Needs you" lists (325). */
export function CarryingOn({ read }: { read: ReadResult<MandatesView> }): React.JSX.Element {
  const { data: view, hubTime } = read;
  const [outcomes, setOutcomes] = useState<ReadonlyMap<number, { initiative: number; came: WriteOutcome }>>(() => new Map());
  return (
    <Section title="Carrying on">
      {view.notice === null ? null : <p className="text-muted m-0 text-sm">{view.notice}</p>}
      {view.decides ? null : <p className="text-warn-text m-0">{DECISIONS_OFF}</p>}
      {view.mandates.length === 0 ? <p className="m-0">{NOTHING_CARRIED}</p> : null}
      <Stopped outcomes={outcomes} />
      <ul className="m-0 flex list-none flex-col gap-3 p-0">
        {view.mandates.map((mandate) => (
          <li key={mandate.mandate}>
            <MandateCard
              mandate={mandate}
              hubNow={hubTime}
              onStop={(came) => {
                const { initiative } = mandate.parts;
                setOutcomes((all) => new Map(all).set(mandate.mandate, { initiative, came }));
              }}
            />
          </li>
        ))}
      </ul>
    </Section>
  );
}
