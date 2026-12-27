import { StandingReach } from "../data/constants";
import type { StandingRow, StandingView } from "../data/known-schemas";
import type { ReadResult } from "../data/reads";
import { Day } from "../look/Day";
import { Section } from "../look/Section";

/** Whom an answer is for: a program or a member by name, or everything. */
function reachOf({ reach, program, member, member_name: name }: StandingRow): string {
  switch (reach) {
    case StandingReach.All:
      return "everything";
    case StandingReach.Program:
      return `program ${program ?? ""}`;
    case StandingReach.Member:
      return name ?? member ?? "";
  }
}

/** The active standing answers, each whole, by the number `amoeba withdraw` takes. */
export function StandingAnswers({ read }: { read: ReadResult<StandingView> }): React.JSX.Element {
  const { standing } = read.data;
  if (standing.length === 0) {
    return (
      <Section title="Standing answers">
        <p className="text-muted m-0">No standing answers.</p>
      </Section>
    );
  }
  return (
    <Section title="Standing answers" list>
      {standing.map((row) => (
        <li key={row.standing_id} className="flex flex-col gap-1 py-1">
          <span className="text-muted flex flex-wrap gap-x-4 text-sm">
            <span>{row.standing_id}</span>
            <span className="wrap-anywhere">{reachOf(row)}</span>
            <Day at={row.given_at} hubNow={read.hubTime} />
          </span>
          <span className="whitespace-pre-wrap wrap-anywhere">{row.text}</span>
        </li>
      ))}
    </Section>
  );
}
