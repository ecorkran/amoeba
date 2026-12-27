import { RulesState } from "../data/constants";
import { Card } from "../look/Card";
import { Section } from "../look/Section";
import { MarkerState, StateMarker } from "../look/StateMarker";
import { Checkout } from "./Checkout";
import type { KnownMember, KnownProgram } from "./group";
import { ADD_COMMAND, COMMITTED_NOTE, STATE_WORDS } from "./words";

function AddCommand(): React.JSX.Element {
  return <code className="font-mono">{ADD_COMMAND}</code>;
}

interface MemberProps {
  member: KnownMember;
  hubNow: Date;
}

/** One member of a program: what it takes from others there, and its checkouts. */
function Member({ member, hubNow }: MemberProps): React.JSX.Element {
  const { dependencies, checkouts } = member;
  return (
    <Section title={member.name} level={4}>
      {dependencies.length === 0 ? null : (
        <p className="m-0 text-sm wrap-anywhere">
          <span className="text-muted">depends on</span>{" "}
          {dependencies.map(({ name, consumed }) => `${name} (${consumed})`).join(", ")}
        </p>
      )}
      {checkouts.length === 0 ? (
        <p className="m-0 flex flex-col text-sm">
          <StateMarker state={MarkerState.Attention} text={STATE_WORDS[RulesState.NoCheckout]} />
          <span className="text-muted">
            <AddCommand /> in its repo on a machine registers the checkout there.
          </span>
        </p>
      ) : (
        <ul className="m-0 flex list-none flex-col gap-3 p-0">
          {checkouts.map((checkout) => (
            <Checkout key={checkout.row.checkout_id} checkout={checkout} hubNow={hubNow} />
          ))}
        </ul>
      )}
    </Section>
  );
}

function Program({ program, hubNow }: { program: KnownProgram; hubNow: Date }): React.JSX.Element {
  const { concept, members } = program;
  return (
    <Card>
      <Section title={program.program} level={3}>
        <p className="text-muted m-0 text-sm wrap-anywhere">
          {concept === null ? "no concept" : `concept: ${concept.member}, ${concept.path}`}
        </p>
        {members.length === 0 ? <p className="text-muted m-0">No members.</p> : null}
        {members.map((member) => (
          <div key={member.id} className="border-border border-t pt-3 pb-1">
            <Member member={member} hubNow={hubNow} />
          </div>
        ))}
      </Section>
    </Card>
  );
}

/** Every program with its members, and where each is checked out; or that there is none. */
export function Programs({
  programs,
  hubNow,
}: {
  programs: readonly KnownProgram[];
  hubNow: Date;
}): React.JSX.Element {
  if (programs.length === 0) {
    return (
      <Section title="Programs">
        <p className="m-0">
          Nothing is registered. <AddCommand /> in a repo registers it.
        </p>
      </Section>
    );
  }
  return (
    <Section title="Programs">
      <p className="text-muted m-0 text-sm">{COMMITTED_NOTE}</p>
      {programs.map((program) => (
        <Program key={program.program} program={program} hubNow={hubNow} />
      ))}
    </Section>
  );
}
