import {
  CANCEL_MESSAGE_OPERATION,
  CancelMessageOutcome,
  WRITE_TO_SESSION_OPERATION,
  WriteToSessionOutcome,
} from "./constants";
import type { UserMessage } from "./message-schemas";
import { cancelMessageResultSchema, writeToSessionResultSchema } from "./write-schemas";
import { write, type WriteFailure } from "./writes";

/** What the user typed, and to which session. */
export interface NewMessage {
  session: string;
  text: string;
  /** The agent's line shown above the box; null when the text answers none. */
  question: string | null;
  /** The page's UUID for this text: the hub stores one message for a key, however often it is sent. */
  key: string;
  /** The undelivered message this one is sent instead of. It brings its question, so `question` is null. */
  replaces: string | null;
}

/** `write_to_session`: send a message to a session. Never rejects, and never sends twice by itself. */
export async function sendMessage(message: NewMessage): Promise<{ kind: "sent"; message: UserMessage } | WriteFailure> {
  const reply = await write(WRITE_TO_SESSION_OPERATION, { ...message }, writeToSessionResultSchema);
  if ("kind" in reply) return reply;
  const { result } = reply;
  if (result.outcome === WriteToSessionOutcome.Rejected) {
    return { kind: "not_taken", message: result.problems.join(" ") };
  }
  return { kind: "sent", message: result.message };
}

/** `cancel_message`: end an open or undelivered message. Never rejects, and never sends twice. */
export async function sendCancel(id: string): Promise<{ kind: "cancelled"; message: UserMessage } | WriteFailure> {
  const reply = await write(CANCEL_MESSAGE_OPERATION, { id }, cancelMessageResultSchema);
  if ("kind" in reply) return reply;
  const { result } = reply;
  if (result.outcome === CancelMessageOutcome.Rejected) {
    return { kind: "not_taken", message: result.problems.join(" ") };
  }
  return { kind: "cancelled", message: result.message };
}
