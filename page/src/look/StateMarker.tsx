import { cn } from "./cn";

/** What a marker says about the thing it sits by. */
export const MarkerState = {
  /** Working as it should. */
  Ok: "ok",
  /** Working, and something needs a look. */
  Attention: "attention",
  /** Not working: no answer, or no sign-in. */
  Down: "down",
  /** A session that waits on a person. */
  Waiting: "waiting",
  /** A session that finished and handed nothing over. */
  Idle: "idle",
  /** A session that said it was working, too long ago to be sure. */
  Silent: "silent",
  /** Nothing is known. */
  Unknown: "unknown",
} as const;
export type MarkerState = (typeof MarkerState)[keyof typeof MarkerState];

/** A mark per state, so the state is never carried by color alone. */
const MARKS: Record<MarkerState, string> = {
  [MarkerState.Ok]: "●",
  [MarkerState.Attention]: "▲",
  [MarkerState.Down]: "○",
  [MarkerState.Waiting]: "◆",
  [MarkerState.Idle]: "■",
  [MarkerState.Silent]: "◌",
  [MarkerState.Unknown]: "–",
};

const TONES: Record<MarkerState, string> = {
  [MarkerState.Ok]: "text-accent-text",
  [MarkerState.Attention]: "text-warn-text",
  [MarkerState.Down]: "text-muted",
  [MarkerState.Waiting]: "text-warn-text",
  [MarkerState.Idle]: "text-muted",
  [MarkerState.Silent]: "text-warn-text",
  [MarkerState.Unknown]: "text-muted",
};

interface StateMarkerProps {
  state: MarkerState;
  /** The state in words, always shown beside the mark. */
  text: string;
}

/** A state as a mark and its words. */
export function StateMarker({ state, text }: StateMarkerProps): React.JSX.Element {
  return (
    <span className={cn("inline-flex items-baseline gap-1 whitespace-nowrap", TONES[state])}>
      <span aria-hidden="true">{MARKS[state]}</span>
      <span>{text}</span>
    </span>
  );
}
