import type { NeedsYouPeriod } from "../data/needs-you-schemas";
import { Section } from "../look/Section";
import { MEASURE_WORDS } from "./words";

/** Which 24 hours a row counts: the newest is first and ends now. */
function periodWords(place: number): string {
  return place === 0 ? "last 24 hours" : `${place} to ${place + 1} days ago`;
}

const CELL = "py-1 pr-4 text-left align-top font-normal";

/** What became of the questions of each of the last days: whether they reached the user. */
export function Measure({ periods }: { periods: readonly NeedsYouPeriod[] }): React.JSX.Element {
  return (
    <Section title="Questions of the last days">
      <table className="w-fit border-collapse text-sm">
        <thead className="text-muted">
          <tr>
            <th scope="col" className={CELL}>
              asked
            </th>
            <th scope="col" className={CELL}>
              {MEASURE_WORDS.reached}
            </th>
            <th scope="col" className={CELL}>
              {MEASURE_WORDS.took_recommendation}
            </th>
            <th scope="col" className={CELL}>
              {MEASURE_WORDS.settled}
            </th>
          </tr>
        </thead>
        <tbody className="tabular-nums">
          {periods.map((period, place) => (
            <tr key={period.until.toISOString()} className="border-border border-t">
              <th scope="row" className={CELL}>
                {periodWords(place)}
              </th>
              <td className={CELL}>{period.reached}</td>
              <td className={CELL}>{period.took_recommendation}</td>
              <td className={CELL}>{period.settled}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Section>
  );
}
