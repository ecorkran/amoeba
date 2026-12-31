import type { SyntheticEvent } from "react";

import { Button } from "../look/Button";

interface TextFormProps {
  label: string;
  text: string;
  /** What the button that sends it says; `null` when it cannot be sent. */
  send: string | null;
  sending: boolean;
  /** Whether it can be sent with nothing in the box. */
  mayBeBlank?: boolean;
  onText: (text: string) => void;
  onSend: () => void;
}

/** One labelled box and the button that sends it, which a blank box holds off unless it may be blank. */
export function TextForm({
  label,
  text,
  send,
  sending,
  mayBeBlank = false,
  onText,
  onSend,
}: TextFormProps): React.JSX.Element {
  const submit = (event: SyntheticEvent): void => {
    event.preventDefault();
    onSend();
  };
  return (
    <form onSubmit={submit} className="flex flex-col items-start gap-2">
      <label className="flex w-full flex-col gap-1 text-sm">
        {label}
        <textarea
          rows={3}
          value={text}
          readOnly={sending}
          onChange={(event) => {
            onText(event.target.value);
          }}
          className="border-border bg-page text-text box-border w-full rounded-md border p-2 font-sans text-base"
        />
      </label>
      {send === null ? null : (
        <Button
          type="submit"
          disabled={sending || (!mayBeBlank && text.trim() === "")}
          className="border-accent bg-accent-soft font-semibold"
        >
          {send}
        </Button>
      )}
    </form>
  );
}
