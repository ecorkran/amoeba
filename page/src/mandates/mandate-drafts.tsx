import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";

import { PLAN_NUMBER_MAX, StepPhase, STOPS_MAX, type WorkOrder } from "../data/constants";
import type { MandateParts } from "../data/mandate-schemas";
import type { GiveOutcome } from "../data/mandate-writes";
import { newKey } from "../data/new-key";

/** What the user has picked in one session's form, as typed, and what came of pressing the button. */
export interface MandateDraft {
  initiative: string;
  /** Null until the user picks one: none is picked for them. */
  order: WorkOrder | null;
  stops: string;
  through: StepPhase;
  lastSlice: string;
  /** Of what is picked: a second press carries the same one. */
  key: string;
  /** Whether the press with `key` got no reply, so the hub may hold its mandate. */
  unanswered: boolean;
  sending: boolean;
  outcome: GiveOutcome | null;
}

export type Picks = Pick<MandateDraft, "initiative" | "order" | "stops" | "through" | "lastSlice">;

export const BLANK_DRAFT: MandateDraft = {
  initiative: "",
  order: null,
  stops: "",
  through: StepPhase.Build,
  lastSlice: "",
  key: "",
  unanswered: false,
  sending: false,
  outcome: null,
};

/** A number as an initiative or a slice has one; null for anything else. */
function planNumber(text: string): number | null {
  const number = /^\d+$/.test(text.trim()) ? Number(text) : 0;
  return number >= 1 && number <= PLAN_NUMBER_MAX ? number : null;
}

/** The numbers in a text with commas or spaces between them, and what in it is none. */
function planNumbers(text: string): { numbers: number[]; wrong: string[] } {
  const words = text.split(/[\s,;]+/).filter((word) => word !== "");
  const numbers = new Set<number>();
  const wrong: string[] = [];
  for (const word of words) {
    const number = planNumber(word);
    if (number === null) wrong.push(word);
    else numbers.add(number);
  }
  return { numbers: [...numbers], wrong };
}

/** What is picked as a mandate has it, null while something is missing, and what in it is no number. */
export function readPicks({ initiative, order, stops, through, lastSlice }: Picks): {
  parts: Omit<MandateParts, "conditions"> | null;
  problems: string[];
} {
  const number = planNumber(initiative);
  const { numbers, wrong } = planNumbers(stops);
  const last = planNumber(lastSlice);
  const problems = [
    ...(initiative.trim() !== "" && number === null ? [`${initiative.trim()} is not the number of an initiative.`] : []),
    ...wrong.map((word) => `${word} is not the number of a slice.`),
    ...(numbers.length > STOPS_MAX ? [`There are more than ${STOPS_MAX.toString()} places to stop.`] : []),
    ...(lastSlice.trim() !== "" && last === null ? [`${lastSlice.trim()} is not the number of a slice.`] : []),
  ];
  if (problems.length > 0 || number === null || order === null) return { parts: null, problems };
  const parts = {
    initiative: number,
    order,
    through,
    last_slice: last,
    stops: numbers.map((slice) => ({ slice, phase: StepPhase.Design, passed: false })),
  };
  return { parts, problems };
}

interface MandateDrafts {
  drafts: ReadonlyMap<string, MandateDraft>;
  /** Take what is picked for a session: it is another mandate then. */
  pick: (session: string, picks: Partial<Picks>) => void;
  change: (session: string, changes: Partial<Omit<MandateDraft, "key">>) => void;
}

const DraftsContext = createContext<MandateDrafts | null>(null);

/** Holds what is picked and not given, in memory, above what the address shows, as the messages are held. */
export function MandateDraftsProvider({ children }: { children: ReactNode }): React.JSX.Element {
  const [drafts, setDrafts] = useState<ReadonlyMap<string, MandateDraft>>(() => new Map());
  const change = useCallback((session: string, changes: Partial<MandateDraft>) => {
    setDrafts((all) => new Map(all).set(session, { ...(all.get(session) ?? BLANK_DRAFT), ...changes }));
  }, []);
  const pick = useCallback(
    (session: string, picks: Partial<Picks>) => {
      change(session, { ...picks, key: newKey(), unanswered: false, outcome: null });
    },
    [change],
  );
  const value = useMemo(() => ({ drafts, pick, change }), [drafts, pick, change]);
  return <DraftsContext value={value}>{children}</DraftsContext>;
}

/** @throws {Error} outside a {@link MandateDraftsProvider}. */
export function useMandateDrafts(): MandateDrafts {
  const drafts = useContext(DraftsContext);
  if (drafts === null) throw new Error("no MandateDraftsProvider is above this component");
  return drafts;
}
