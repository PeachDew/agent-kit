# Inbox: where the current way of working fell short

One line per entry, newest at the bottom. Write it the moment it happens and do not tidy it. An entry that later repeats, or that cost real time, becomes a probe.

```
- DATE | WHERE | TAG: what you were doing, what went wrong, what it cost
```

Tags, optional, one word:

| Tag | Use when |
|---|---|
| `steer` | You changed a mechanism in a plan or a design. End the line with `(mine)` if the reason was something only you knew, or `(in repo)` if the agent could have found it |
| `redo` | You rejected finished work or had it done again |
| `trust` | You had to check the work yourself before believing it |
| `limit` | You hit the plan's usage limit. Say what was running |
| `watch` | You stayed to supervise a step you wanted to leave alone |

Anything else needs no tag.

To add a line from any directory, put this in the shell profile once. It finds this checkout through the link the installer made, so it works only when the kit was installed as links (the default).

```bash
snag() {
  local file="$(dirname "$(readlink ~/.claude/CLAUDE.md)")/failures.md"
  if [ $# -eq 0 ]; then
    # No text: open the inbox, whose top explains what to write and the tags.
    if command -v nvim >/dev/null; then nvim "$file"; else sh -c '${EDITOR:-less} "$1"' _ "$file"; fi
    return
  fi
  printf -- '- %s | %s | %s\n' "$(date +%F)" "$(basename "$PWD")" "$*" >> "$file"
}
```

```bash
snag "steer: plan cached prices in Redis, moved it to SQLite because Redis is going away (mine)"
```

Quote the text, so that an apostrophe or a question mark does not confuse the shell. Away from a terminal, edit this file directly.

Run `snag` with no text to open this file, in Neovim when it is installed and otherwise in `$EDITOR`, to reread the format and tags before writing an entry.

## Entries

