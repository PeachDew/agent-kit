Two passages, X and Y, say much the same thing. Write five multiple-choice questions about facts that BOTH passages state, so either passage alone is enough to answer them. Each question has four options, A to D, exactly one correct. Reply with JSON only: [{"q": "...", "options": {"A": "...", "B": "...", "C": "...", "D": "..."}, "answer": "A"}]

Passage X:
1. Read `obsidian.json`: `~/Library/Application Support/obsidian/obsidian.json` on macOS, `~/.config/obsidian/obsidian.json` on Linux.
2. In its `vaults` object, take the entry with `"open": true` (or the only entry). Its `path` is the vault root.

Passage Y:
1. Read `obsidian.json`:
   - macOS: `~/Library/Application Support/obsidian/obsidian.json`
   - Linux: `~/.config/obsidian/obsidian.json`
2. Parse the `vaults` object and pick the entry with `"open": true` (or the only
   entry). Its `path` field is the vault root.
3. Write all notes under that root.

=== REPLY ===
[{"q": "Where is obsidian.json located on macOS?", "options": {"A": "~/.config/obsidian/obsidian.json", "B": "~/Library/Application Support/obsidian/obsidian.json", "C": "~/Library/Preferences/obsidian/obsidian.json", "D": "~/Documents/obsidian/obsidian.json"}, "answer": "B"}, {"q": "Where is obsidian.json located on Linux?", "options": {"A": "~/.obsidian/obsidian.json", "B": "/etc/obsidian/obsidian.json", "C": "~/.config/obsidian/obsidian.json", "D": "~/.local/share/obsidian/obsidian.json"}, "answer": "C"}, {"q": "Which object in obsidian.json contains the vault entries?", "options": {"A": "workspaces", "B": "settings", "C": "notes", "D": "vaults"}, "answer": "D"}, {"q": "Which vault entry should be selected?", "options": {"A": "The entry with \"open\": true, or the only entry", "B": "The most recently created entry", "C": "The first entry alphabetically", "D": "The entry with \"default\": true"}, "answer": "A"}, {"q": "Which field of the selected vault entry gives the vault root?", "options": {"A": "root", "B": "dir", "C": "path", "D": "location"}, "answer": "C"}]
