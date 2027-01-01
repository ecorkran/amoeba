import { z } from "zod";

import { UserMessageState } from "./constants";
import { hubTimestamp, memberNameSchema } from "./schemas";

/** `operations/user_message_models.py: UserMessageView`: what the user typed to one session. */
export const userMessageSchema = z.object({
  id: z.string(),
  /** The number of the record of its words. */
  said: z.number().int(),
  member: memberNameSchema,
  session_id: z.string(),
  machine: z.string(),
  /** The user's words, as typed. */
  text: z.string(),
  /** The agent's line they answer. */
  question: z.string().nullable(),
  state: z.enum(UserMessageState),
  reason: z.string().nullable(),
  created_at: hubTimestamp,
  /** Since when `state` holds. */
  state_changed_at: hubTimestamp,
  expires_at: hubTimestamp,
  /** The agent's answer. */
  reply: z.string().nullable(),
  /** The number of the case they answer; null when they answer none. */
  case: z.number().int().nullable(),
  /** The number of the mandate that was given with it, also once that has ended; null when it gave none. */
  mandate: z.number().int().nullable(),
});

export type UserMessage = z.output<typeof userMessageSchema>;
