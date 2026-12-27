import { callRouteOf, loadFixture } from "../../dev/fixture-server.ts";
import { CALL_PATH_PREFIX, LIST_OPERATION } from "../data/constants";
import { replyEnvelopeSchema } from "../data/schemas";
import type { Route } from "./fake-hub";

const FULL = loadFixture("full");

/** The `full` set's reply to this operation, asked with this document. */
export function fullReply(operation: string, document: Record<string, unknown> = {}): Route {
  const route = callRouteOf(FULL, CALL_PATH_PREFIX + operation, { document });
  if (route === undefined || "drop" in route) {
    throw new Error(`the full set has no ${operation} for ${JSON.stringify(document)}`);
  }
  return { kind: "reply", status: route.status, body: route.body };
}

/** The `full` set's reply to a list of this subject, with any other keys of its document. */
export function fullList(subject: string, more: Record<string, unknown> = {}): Route {
  return fullReply(LIST_OPERATION, { subject, ...more });
}

/** The result inside that reply, still unread. */
export function fullResult(subject: string, more: Record<string, unknown> = {}): unknown {
  const route = fullList(subject, more);
  const envelope = replyEnvelopeSchema.parse(route.kind === "reply" ? route.body : undefined);
  if (envelope.outcome !== "done") throw new Error(`the full set refuses the list of ${subject}`);
  return envelope.result;
}
