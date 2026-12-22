import type { MachineLine, MachinesView } from "../data/schemas";
import type { ReadResult } from "../data/reads";
import { Age } from "../look/Age";
import { ListRow } from "../look/ListRow";
import { Section } from "../look/Section";
import { MarkerState, StateMarker } from "../look/StateMarker";

function MachineDetail({ machine, hubNow }: { machine: MachineLine; hubNow: Date }): React.JSX.Element {
  if (machine.local) return <>this machine</>;
  return (
    <>
      {machine.client_version === null ? null : <span className="mr-4">{machine.client_version}</span>}
      {machine.last_called_at === null ? (
        <span>no calls yet</span>
      ) : (
        <Age since={machine.last_called_at} hubNow={hubNow} before="last call" after="ago" />
      )}
    </>
  );
}

/** The machines that may call the hub, and which are behind it. */
export function MachinesPanel({ read }: { read: ReadResult<MachinesView> | undefined }): React.JSX.Element {
  if (read === undefined) {
    return (
      <Section title="Machines">
        <p className="text-muted m-0">Reading…</p>
      </Section>
    );
  }
  const { machines } = read.data;
  return (
    <Section title="Machines" list={machines.length > 0}>
      {machines.length === 0 ? (
        <p className="text-muted m-0">No machines.</p>
      ) : (
        machines.map((machine) => (
          <ListRow
            key={machine.name}
            title={machine.name}
            detail={<MachineDetail machine={machine} hubNow={read.hubTime} />}
            trailing={
              machine.behind === true ? (
                <StateMarker state={MarkerState.Attention} text="behind" />
              ) : undefined
            }
          />
        ))
      )}
    </Section>
  );
}
