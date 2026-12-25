/** What a shell takes as it is, in Python's `shlex.quote`. */
const SHELL_SAFE = /^[\w@%+=:,./-]+$/;

/** `text` as one word of a shell command, as Python's `shlex.quote` writes it. */
export function shellQuoted(text: string): string {
  return SHELL_SAFE.test(text) ? text : `'${text.replaceAll("'", `'"'"'`)}'`;
}

/** The command that answers a waiting question (cli/render/commands.py: answer_command). */
export function answerCommand(question: { run_id: string; paused_at: string }): string {
  const { run_id: runId, paused_at: pausedAt } = question;
  return `amoeba answer ${shellQuoted(runId)} --paused-at ${shellQuoted(pausedAt)} --text "<your answer>"`;
}
