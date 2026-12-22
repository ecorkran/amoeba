import { HEADER_HUB_TIME, REQUEST_TIMEOUT_MS } from "./constants";
import { replyEnvelopeSchema } from "./schemas";

/** What a POST to the hub came to. */
export type PostOutcome =
  | { kind: "done"; result: unknown; hubTime: Date | null }
  | { kind: "refused"; code: string; message: string; hubTime: Date | null }
  /** Nothing usable came back: no connection, no answer in time, or not a hub reply. */
  | { kind: "no_answer"; reason: string };

/** The hub's time from the reply's header: `null` when it sent none, a reason when it is not a time. */
function hubTimeOf(headers: Headers): { time: Date | null } | { reason: string } {
  const stamp = headers.get(HEADER_HUB_TIME);
  if (stamp === null) return { time: null };
  const moment = new Date(stamp);
  if (Number.isNaN(moment.getTime())) return { reason: `the hub's ${HEADER_HUB_TIME} header was not a time: ${stamp}` };
  return { time: moment };
}

/** The text of a reply, or the reason there is none. */
async function fetchText(
  path: string,
  body: unknown,
  signal: AbortSignal,
): Promise<{ text: string; headers: Headers } | { reason: string }> {
  try {
    const response = await fetch(path, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal,
    });
    return { text: await response.text(), headers: response.headers };
  } catch (error) {
    // A refused connection, a dropped one and our own timeout all reject here, and all
    // mean the hub gave no answer. Any of them is reported as that, with its words.
    return { reason: error instanceof Error ? error.message : String(error) };
  }
}

/**
 * POST `body` as JSON to `path` on the page's own origin, with the cookie, giving the
 * request {@link REQUEST_TIMEOUT_MS}. Nothing is kept in `localStorage` or `sessionStorage`.
 */
export async function post(path: string, body: unknown): Promise<PostOutcome> {
  const controller = new AbortController();
  const timer = setTimeout(() => {
    controller.abort(new Error(`no answer in ${(REQUEST_TIMEOUT_MS / 1000).toString()} seconds`));
  }, REQUEST_TIMEOUT_MS);
  try {
    const fetched = await fetchText(path, body, controller.signal);
    if ("reason" in fetched) return { kind: "no_answer", reason: fetched.reason };
    return outcomeOf(fetched.text, fetched.headers);
  } finally {
    clearTimeout(timer);
  }
}

function outcomeOf(text: string, headers: Headers): PostOutcome {
  let json: unknown;
  try {
    json = JSON.parse(text);
  } catch {
    // Not JSON: a proxy's error page or the like, which is not an answer from the hub.
    return { kind: "no_answer", reason: "the reply was not JSON" };
  }
  const envelope = replyEnvelopeSchema.safeParse(json);
  if (!envelope.success) return { kind: "no_answer", reason: "the reply was not a hub reply" };
  const stamped = hubTimeOf(headers);
  if ("reason" in stamped) return { kind: "no_answer", reason: stamped.reason };
  const hubTime = stamped.time;
  if (envelope.data.outcome === "done") {
    return { kind: "done", result: envelope.data.result, hubTime };
  }
  return { kind: "refused", code: envelope.data.code, message: envelope.data.message, hubTime };
}
