---
docType: reference
purpose: Provenance of the captured Claude Code hook input
dateCreated: 20261224
dateUpdated: 20261224
---

# Claude Code hook input

Captured **20261224** from Claude Code **2.1.357** on macOS: an interactive session in a
throwaway checkout, whose hooks copied their stdin to a file. Only paths were changed
(`/home/user/...`); each file is otherwise byte for byte what the hook was given.

| File | Event | How it was made |
|---|---|---|
| `user_prompt_submit.json` | `UserPromptSubmit` | A typed prompt |
| `pre_tool_use_ask.json` | `PreToolUse`, `AskUserQuestion` | A question dialog opened |
| `post_tool_use_ask.json` | `PostToolUse`, `AskUserQuestion` | The same dialog answered |
| `notification_permission_prompt.json` | `Notification`, `permission_prompt` | A Bash command waiting for permission (`--permission-mode default`; auto mode asked nothing) |
| `notification_dialog.json` | `Notification`, `permission_prompt` | A question dialog left open: the same type and text |
| `notification_idle_prompt.json` | `Notification`, `idle_prompt` | About a minute after a turn ended |
| `stop.json` | `Stop` | The end of a turn |
| `stop_failure.json` | `StopFailure` | **Not captured**: an API error cannot be provoked. Built from the example in Claude Code's hooks documentation (https://code.claude.com/docs/en/hooks, read 20261224) |
