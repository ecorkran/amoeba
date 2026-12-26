import type { NeedsYouMachine, WaitingWork } from "../data/needs-you-schemas";
import { Age } from "../look/Age";
import { Section } from "../look/Section";
import { MarkerState, StateMarker } from "../look/StateMarker";
import { Commands } from "./Commands";
import { WORK_WORDS } from "./words";

interface MachineProps {
  machine: NeedsYouMachine;
  hubNow: Date;
}

/** One thing the machine does at its next call. Nothing is asked of the user, who may end the wait. */
function Work({ work, hubNow }: { work: WaitingWork; hubNow: Date }): React.JSX.Element {
  return (
    <li className="border-border flex flex-col gap-1 border-l-2 pl-3 text-sm">
      <span className="wrap-anywhere">
        Waits for its next call: {WORK_WORDS[work.kind]} · {work.member.name} ·{" "}
        <span className="font-mono">{work.run_id}</span> · <Age since={work.since} hubNow={hubNow} after="ago" />
      </span>
      <Commands commands={work.commands} runOn={null} />
    </li>
  );
}

/** How fresh the machine's paused runs are, or why some may be missing above. */
function Report({ machine, hubNow }: MachineProps): React.JSX.Element {
  const { runs_reported_at: reportedAt, runs_problem: problem } = machine;
  if (reportedAt === null && problem === null) {
    return <StateMarker state={MarkerState.Attention} text="has never reported its runs" />;
  }
  return (
    <>
      {reportedAt === null ? null : <Age since={reportedAt} hubNow={hubNow} before="runs reported" after="ago" />}
      {problem === null ? null : (
        <span className="text-warn-text wrap-anywhere">runs may be missing: {problem}</span>
      )}
    </>
  );
}

function Machine({ machine, hubNow }: MachineProps): React.JSX.Element {
  return (
    <li className="flex flex-col gap-2 py-1">
      <span className="flex flex-wrap items-baseline gap-x-4 text-sm">
        <span className="text-base font-medium wrap-anywhere">{machine.name}</span>
        {machine.last_called_at === null ? null : (
          <span className="text-muted">
            <Age since={machine.last_called_at} hubNow={hubNow} before="last call" after="ago" />
          </span>
        )}
        <Report machine={machine} hubNow={hubNow} />
      </span>
      {machine.waiting_work.length === 0 ? null : (
        <ul className="m-0 flex list-none flex-col gap-2 p-0">
          {machine.waiting_work.map((work) => (
            <Work key={`${work.run_id} ${work.paused_at}`} work={work} hubNow={hubNow} />
          ))}
        </ul>
      )}
    </li>
  );
}

/** Every machine that can call: how fresh its part of the list is, and what waits for it. */
export function ReportedMachines({
  machines,
  hubNow,
}: {
  machines: readonly NeedsYouMachine[];
  hubNow: Date;
}): React.JSX.Element {
  return (
    <Section title="Machines" list={machines.length > 0}>
      {machines.length === 0 ? (
        <p className="text-muted m-0">No machines.</p>
      ) : (
        machines.map((machine) => <Machine key={machine.name} machine={machine} hubNow={hubNow} />)
      )}
    </Section>
  );
}
