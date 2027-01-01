import { StepPhase, StepState, WorkOrder } from "../data/constants";
import type { MandateParts } from "../data/mandate-schemas";

/** The parts in words, as in operations/mandate_texts.py; `sentences.json` holds both to the same. */
const PHASES = [StepPhase.Design, StepPhase.Tasks, StepPhase.Build] as const;
const PHASE_WORDS: Record<StepPhase, string> = {
  [StepPhase.Design]: "design",
  [StepPhase.Tasks]: "task breakdown",
  [StepPhase.Build]: "build",
};
/** What a mandate goes as far as. The build includes the merge. */
const END_WORDS: Record<StepPhase, string> = { ...PHASE_WORDS, [StepPhase.Build]: "merge" };

/** What became of a step, as in cli/render/mandates.py: STEP_WORDS. */
export const STEP_WORDS: Record<StepState, string> = {
  [StepState.Claimed]: "given",
  [StepState.Done]: "done",
  [StepState.Failed]: "given up",
  [StepState.Left]: "left to its run",
};

/** As in cli/render/mandates.py. */
export const NOTHING_CARRIED = "No session is carrying on with an initiative.";
export const DECISIONS_OFF = "No step is given now: `stand_in_decides` is off in Amoeba's config.";
export const NOT_RUNNING = "its session is not running";
export const NO_STEP = "no step yet";

/** `design of 324`. */
export function stepWords(slice: number, phase: StepPhase): string {
  return `${PHASE_WORDS[phase]} of ${slice.toString()}`;
}

/** `a`, `a and b`, `a, b and c`. */
function joined(words: readonly string[]): string {
  const last = words.at(-1) ?? "";
  return words.length < 2 ? last : `${words.slice(0, -1).join(", ")} and ${last}`;
}

/** What of the parts the words need; on the page no stop is passed yet when the user picks it. */
type Picked = Pick<MandateParts, "initiative" | "order" | "through" | "last_slice" | "stops">;

function orderWords({ order, through }: Picked): string {
  const phases = PHASES.slice(0, PHASES.indexOf(through) + 1).map((phase) => PHASE_WORDS[phase]);
  if (order === WorkOrder.Phases) return phases.map((phase) => `all ${phase}s`).join(", then ");
  return through === StepPhase.Build ? "each slice end to end" : `the ${joined(phases)} of each slice`;
}

/** The order and how far it goes: `each slice end to end, to the last merge`. */
function workWords(parts: Picked): string {
  const end = END_WORDS[parts.through];
  const last = parts.last_slice;
  return `${orderWords(parts)}, to the ${last === null ? `last ${end}` : `${end} of ${last.toString()}`}`;
}

/** `328 and the build of 330`: where it still stops; empty for nowhere. */
function stopWords({ stops }: Picked): string {
  return joined(
    stops
      .filter(({ passed }) => !passed)
      .map(({ slice, phase }) => (phase === StepPhase.Design ? slice.toString() : `the ${stepWords(slice, phase)}`)),
  );
}

/** What a mandate is, on one line. */
export function partsWords(parts: Picked): string {
  const stops = stopWords(parts);
  return stops === "" ? workWords(parts) : `${workWords(parts)} · stops before ${stops}`;
}

/** What the user says by what they picked, which the hub records as their words. */
export function sentenceOf(parts: Picked): string {
  const stops = stopWords(parts);
  const sentence = `Carry on with initiative ${parts.initiative.toString()}: ${workWords(parts)}.`;
  return stops === "" ? sentence : `${sentence} Stop before ${stops}.`;
}
