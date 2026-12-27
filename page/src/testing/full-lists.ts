import { callRouteOf, loadFixture } from "../../dev/fixture-server.ts";
import { replyEnvelopeSchema } from "../data/schemas";
import type { Route } from "./fake-hub";

const FULL = loadFixture("full");

/** The `full` set's reply to a list of this subject, with any other keys of its document. */
export function fullList(subject: string, more: Record<string, unknown> = {}): Route {
  const route = callRouteOf(FULL, "/view/call/list", { document: { subject, ...more } });
  if (route === undefined || "drop" in route) throw new Error(`the full set has no list of ${subject}`);
  return { kind: "reply", status: route.status, body: route.body };
}

/** The result inside that reply, still unread. */
export function fullResult(subject: string, more: Record<string, unknown> = {}): unknown {
  const route = fullList(subject, more);
  const envelope = replyEnvelopeSchema.parse(route.kind === "reply" ? route.body : undefined);
  if (envelope.outcome !== "done") throw new Error(`the full set refuses the list of ${subject}`);
  return envelope.result;
}
