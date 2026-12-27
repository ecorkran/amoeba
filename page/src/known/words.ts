import { RulesState } from "../data/constants";

/** The command that registers a repo, a program or a checkout. */
export const ADD_COMMAND = "amoeba add";

/** What stands beside the sign of each state but `listed`, as in cli/render/rules.py. */
export const STATE_WORDS: Record<Exclude<RulesState, typeof RulesState.Listed>, string> = {
  [RulesState.NoCheckout]: "No checkout on any machine",
  [RulesState.NoRules]: "Reads no rules",
  [RulesState.NotReported]: "Not reported yet",
  [RulesState.Unreadable]: "Cannot be read",
};

export const COMMITTED_NOTE =
  "The rules files are the committed ones, on the branch named: an edit shows once it is committed there and the machine has reported again.";

/** How much of a commit's id is shown, as in cli/render/rules.py: SHORT_COMMIT_CHARS. */
export const SHORT_COMMIT_CHARS = 7;
