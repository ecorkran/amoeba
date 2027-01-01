import { GIVE_MANDATE_OPERATION, GiveMandateOutcome, type StepPhase, type WorkOrder } from "./constants";
import { giveMandateResultSchema } from "./mandate-schemas";
import { write, type WriteFailure } from "./writes";

/** What the user picked, and for which session. */
export interface NewMandate {
  session: string;
  initiative: number;
  order: WorkOrder;
  /** The slices to stop before. */
  stops: readonly number[];
  through: StepPhase;
  last_slice: number | null;
  /** The page's UUID for what was picked: the hub gives one mandate for a key, however often it is sent. */
  key: string;
}

/** What giving a mandate came to. */
export type GiveOutcome =
  /** The mandate's number, and that of the record of the user's words. */
  { kind: "given"; mandate: number; said: number } | WriteFailure;

/** `give_mandate`: tell a session to carry on with an initiative. Never rejects, and never sends twice by itself. */
export async function giveMandate({ stops, ...picked }: NewMandate): Promise<GiveOutcome> {
  const document = { ...picked, stops: stops.map((slice) => ({ slice })) };
  const reply = await write(GIVE_MANDATE_OPERATION, document, giveMandateResultSchema);
  if ("kind" in reply) return reply;
  const { result } = reply;
  if (result.outcome === GiveMandateOutcome.Rejected) return { kind: "not_taken", message: result.problems.join(" ") };
  return { kind: "given", mandate: result.mandate.mandate, said: result.message.said };
}
