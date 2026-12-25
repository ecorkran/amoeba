---
docType: reference
purpose: Provenance of the captured ps output
dateCreated: 20261224
dateUpdated: 20261224
---

# `ps -axo pid=,ppid=,comm=`

Captured **20261224**. Each file keeps the lines of the chain above the `ps` process and
a few system processes, as printed; the other processes of the machine were left out, and
the home directory is `/home/user`. The walk starts from the parent of `ps`, as it does
in `amoeba`, which starts `ps` itself.

| File | Start pid | The chain above it, nearest first | Expected pid |
|---|---|---|---|
| `macos.txt` | 61637 | `/bin/sh`, `uv`, `/bin/zsh`, `.../_bundled/claude`, `python`, `-zsh`, `login`, `Terminal` | 56805 (`claude`) |
| `linux.txt` | 3605145 | `sh`, `uv`, `bash`, `sshd` | 3605127 (`sshd`) |
| `macos_nested_claude.txt` | 61637 | `/bin/sh`, `uv`, `/bin/zsh`, `claude`, `/bin/zsh`, `.../claude` | 70002 (the inner `claude`) |

- `macos.txt` is from a Bash tool call inside a Claude Code session, under
  `uv run --no-project`.
- `linux.txt` is from the hub host over ssh, with the shell started as `-bash`: Linux
  prints the program's name (`bash`), not that. No Claude Code runs there, so `sshd`
  stands in for the client.
- `macos_nested_claude.txt` is **edited** from `macos.txt`: two processes (70001, 70002)
  are inserted, a second `claude` started from the first one's shell.
