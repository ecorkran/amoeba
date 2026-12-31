import { Writing } from "../data/constants";

/** What becomes of an answer to a case, said before the user sends it. */
export const BEFORE_WORDS: Record<Writing, string> = {
  [Writing.ToldAtOnce]: "The session is told now, and reads this when its turn ends.",
  [Writing.WhenItChecks]:
    "The session reads this when it next checks its inbox. If it is sitting at its prompt, that may be only after someone types there.",
  [Writing.Behind]:
    "This is recorded, but the session is not told: that machine needs an upgrade. Answer in its window too.",
  [Writing.Ended]: "This is recorded, but nothing is told: the session that asked is not running.",
};

/** What was told, once the answer is recorded. */
export const AFTER_WORDS: Record<Writing, string> = {
  [Writing.ToldAtOnce]: "The session is told, and reads it when its turn ends.",
  [Writing.WhenItChecks]: "The session reads it when it next checks its inbox.",
  [Writing.Behind]: "Nothing was told: the session that asked needs an upgrade. Answer in its window.",
  [Writing.Ended]: "Nothing was told: the session that asked is not running.",
};
