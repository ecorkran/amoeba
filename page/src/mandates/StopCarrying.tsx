import { Button } from "../look/Button";

interface StopCarryingProps {
  initiative: number;
  /** What the button that asks once more says. */
  label: string;
  /** Whether the first press was made, and the second is waited for. */
  asking: boolean;
  sending: boolean;
  onAsk: (asking: boolean) => void;
  onStop: () => void;
}

/** Ends a mandate, once the user says so twice: the first press says what goes on all the same. */
export function StopCarrying({ initiative, label, asking, sending, onAsk, onStop }: StopCarryingProps): React.JSX.Element {
  return (
    <>
      <Button
        aria-expanded={asking}
        disabled={sending}
        className="self-start"
        onClick={() => {
          onAsk(!asking);
        }}
      >
        {asking ? "Do not stop" : label}
      </Button>
      {asking ? (
        <div className="flex flex-col items-start gap-2">
          <p className="m-0">
            Stop carrying on with {initiative}? A run that is under way goes on, and no next step is started.
          </p>
          <Button disabled={sending} className="border-accent bg-accent-soft font-semibold" onClick={onStop}>
            Stop carrying on
          </Button>
        </div>
      ) : null}
    </>
  );
}
