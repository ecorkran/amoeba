import type { Case } from "../data/case-schemas";
import { BasisKind, CaseReason } from "../data/constants";
import { CLOSED_WORDS, closingLabel, decisionLabel, detailLabel, isOfMandate, NEEDS_WORDS, reasonWords, STATE_WORDS } from "./case-words";
import { Speaker } from "./events";
import { Fact, Facts, Program, RecordLink, Text, When } from "./record-parts";

type Basis = Case["based_on"][number];

/** What has a page of its own: the PM's words, by the number of their record. */
type Recorded = Extract<Basis, { kind: typeof BasisKind.Standing | typeof BasisKind.Said }>;

/** What a kind that is no record of the PM's is called, whose its text is, and what that text says. */
function namedBy(basis: Exclude<Basis, Recorded>): { name: string; label: string; speaker?: Speaker } {
  switch (basis.kind) {
    case BasisKind.LookUp:
      return { name: `look-up ${basis.number.toString()}`, label: "What it showed", speaker: Speaker.Amoeba };
    case BasisKind.Mandate:
      return { name: `mandate ${basis.number.toString()}`, label: "Those words", speaker: Speaker.Pm };
    case BasisKind.Rule:
      return { name: `the rules file ${basis.path}`, label: "What it says" };
    case BasisKind.Judgment:
      return { name: "no record", label: "What decided it", speaker: Speaker.Amoeba };
  }
}

/** One thing the decision rests on: its record, by its number, and its words as they were then. A look-up is part of
 * this case, so it has no record of its own, and its text is Amoeba's. A rules file is named by its path. */
function RestsOn({ basis }: { basis: Basis }): React.JSX.Element {
  if (basis.kind !== BasisKind.Standing && basis.kind !== BasisKind.Said) {
    const named = namedBy(basis);
    return (
      <li className="border-border flex flex-col gap-2 border-l-2 pl-3">
        <Facts>
          <Fact label="Rests on">{named.name}</Fact>
          <When label="Given" at={basis.given_at} />
        </Facts>
        <Text label={named.label} speaker={named.speaker}>
          {basis.text}
        </Text>
      </li>
    );
  }
  const number = basis.number.toString();
  const [record, name] =
    basis.kind === BasisKind.Standing
      ? [`standing:${number}`, `standing answer ${number}`]
      : [`said:${number}`, `the PM's words number ${number}`];
  return (
    <li className="border-border flex flex-col gap-2 border-l-2 pl-3">
      <Facts>
        <Fact label="Rests on">
          <RecordLink record={record}>{name}</RecordLink>
        </Fact>
        <When label="Given" at={basis.given_at} />
      </Facts>
      <Text label="Before those words" speaker={Speaker.Agent}>
        {basis.question}
      </Text>
      <Text label="Those words" speaker={Speaker.Pm}>
        {basis.text}
      </Text>
    </li>
  );
}

/** What was asked, what Amoeba decided and on what, and what became of it (320 UI Specifications). */
function Judgement({ shown }: { shown: Case }): React.JSX.Element {
  const declined = shown.reason === CaseReason.Declined;
  return (
    <>
      <Text label="Asked" speaker={Speaker.Agent}>
        {isOfMandate(shown.reason) ? null : shown.asked}
      </Text>
      <Text label="The question" speaker={Speaker.Amoeba}>
        {shown.question}
      </Text>
      <Text label="Amoeba would" speaker={Speaker.Amoeba}>
        {shown.recommendation}
      </Text>
      <Text label={decisionLabel(shown)} speaker={Speaker.Amoeba}>
        {shown.decision}
      </Text>
      {shown.based_on.length === 0 ? null : (
        <ul aria-label="What it rests on" className="m-0 flex list-none flex-col gap-3 p-0">
          {shown.based_on.map((basis) => (
            <RestsOn key={`${basis.kind}:${String(basis.path ?? basis.number)}`} basis={basis} />
          ))}
        </ul>
      )}
      <Text label={detailLabel(shown.reason)} speaker={declined ? Speaker.Agent : Speaker.Amoeba}>
        {shown.detail}
      </Text>
      {shown.closed === null ? null : (
        <Text label={closingLabel(shown.closed)} speaker={shown.closed.said === null ? undefined : Speaker.Pm}>
          {shown.closed.words}
        </Text>
      )}
    </>
  );
}

/** A question an agent handed to the PM: the case whole, the agent's message folded. */
export function CaseRecord({ shown }: { shown: Case }): React.JSX.Element {
  const { closed } = shown;
  return (
    <>
      <Facts>
        <Fact label="State">{STATE_WORDS[shown.state]}</Fact>
        <Fact label="Why">{shown.reason === null ? null : reasonWords(shown.reason)}</Fact>
        <Fact label="Needs of you">{shown.needs === null ? null : NEEDS_WORDS[shown.needs]}</Fact>
        <When label="Opened" at={shown.opened_at} />
        <When label="Decided at" at={shown.decided_at} />
        <When label="Closed" at={closed === null ? null : closed.at} />
        <Fact label="Closed because">{closed === null ? null : CLOSED_WORDS[closed.reason]}</Fact>
        <Fact label="By the words">
          {closed === null || closed.said === null ? null : <RecordLink record={`said:${closed.said.toString()}`} />}
        </Fact>
        <Fact label="Through">{closed === null ? null : closed.via}</Fact>
        <Fact label="As recommended">{closed?.took_recommendation === true ? "yes" : null}</Fact>
        <Fact label="Programs">
          {shown.programs.length === 0
            ? null
            : shown.programs.map((program) => (
                <span key={program} className="mr-3">
                  <Program program={program} />
                </span>
              ))}
        </Fact>
        <Fact label="Directory">{shown.directory}</Fact>
        <Fact label="Model">{shown.model}</Fact>
        <Fact label="Cost">{shown.cost_usd === null ? null : `$${shown.cost_usd.toFixed(3)}`}</Fact>
        <Fact label="Took">{shown.seconds === null ? null : `${shown.seconds.toFixed(1)} s`}</Fact>
      </Facts>
      <Judgement shown={shown} />
      {isOfMandate(shown.reason) ? null : (
        <details>
          <summary className="cursor-pointer">The agent's message</summary>
          <div className="border-border mt-1 border-l-2 pl-3">
            <Text label="Message" speaker={Speaker.Agent} cut={shown.message_cut}>
              {shown.message}
            </Text>
          </div>
        </details>
      )}
    </>
  );
}
