import { useId } from "react";

import { SessionState } from "../board/SessionState";
import type { SessionRow } from "../data/schemas";

interface SessionPickerProps {
  sessions: readonly SessionRow[];
  /** The id of the one picked; null for none. */
  picked: string | null;
  disabled: boolean;
  onPick: (session: string) => void;
}

/** The sessions a message can go to, of which the user picks one: none is picked for them. */
export function SessionPicker({ sessions, picked, disabled, onPick }: SessionPickerProps): React.JSX.Element {
  const name = useId();
  return (
    <fieldset disabled={disabled} className="border-border m-0 flex min-w-0 flex-col gap-2 rounded-md border p-2 text-sm">
      <legend className="px-1">Send it to</legend>
      {sessions.map(({ session_id: id, client, machine, directory, report }) => (
        <label key={id} className="flex items-baseline gap-2">
          <input
            type="radio"
            name={name}
            checked={picked === id}
            onChange={() => {
              onPick(id);
            }}
          />
          <span className="min-w-0 wrap-anywhere">
            <SessionState report={report} /> {client} on {machine}, <span className="font-mono">{directory}</span>
            {report === null || report.line === null ? null : <span className="text-muted block">{report.line}</span>}
          </span>
        </label>
      ))}
    </fieldset>
  );
}
