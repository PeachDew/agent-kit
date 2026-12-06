# Custom instructions for chat and research services

The owner's standing instructions for services that are not coding agents. Coding agents get `AGENTS.md`; these files carry the same rules to the places it does not reach.

| File | What it holds |
|---|---|
| `core.txt` | The shared core: the two aims, how sure to be, how to write, and the line that makes the instructions report their own problems. Identical for every service |
| `claude-web.txt` | The layer for Claude on the web: explaining, exploring versus doing, and a short source preference for when it searches |
| `perplexity.txt` | The layer for Perplexity: the full source preference and how to weigh claims |

A service gets the core followed by its layer. The files are plain text, exactly as pasted, so one command puts the full text on the clipboard (macOS):

```bash
cat services/core.txt services/claude-web.txt | pbcopy   # Claude: Settings, personal preferences
cat services/core.txt services/perplexity.txt | pbcopy   # Perplexity: Settings, Personalization, custom instructions
```

Sizes on 2026-12-06: 3,070 characters for Claude, 2,675 for Perplexity. Perplexity's field was reported in 2024 to hold 1,500 characters, and its help pages state no limit. If the full text is refused, paste the first paragraph of `core.txt` (the two aims) followed by `perplexity.txt`, which comes to about 1,500.

## Keeping them right

- The services do not read this repository. After a file changes here, paste it again.
- A rule that also appears in `AGENTS.md` keeps the same wording here. When `AGENTS.md` changes, change `core.txt` to match.
- The last line of the core asks the service to say when an instruction got in the way. When one does, add a line to `failures.md` and change the file here, not only the text in the service.
- None of this text has been tested the way the skills were: these services cannot be run with and without it from here. A line stays because the owner wants it.
