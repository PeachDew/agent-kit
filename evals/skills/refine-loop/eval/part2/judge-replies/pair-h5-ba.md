Two versions of the same passage of technical writing follow. Which one reads better for a technical reader, judged on clarity (the meaning comes across on the first read) and naturalness (it sounds like a careful person wrote it)? Reply with one line: the letter A or B, a dash, and one sentence of reason.

Version A:
1. Read `obsidian.json`: `~/Library/Application Support/obsidian/obsidian.json` on macOS, `~/.config/obsidian/obsidian.json` on Linux.
2. In its `vaults` object, take the entry with `"open": true` (or the only entry). Its `path` is the vault root.

Version B:
1. Read `obsidian.json`:
   - macOS: `~/Library/Application Support/obsidian/obsidian.json`
   - Linux: `~/.config/obsidian/obsidian.json`
2. Parse the `vaults` object and pick the entry with `"open": true` (or the only
   entry). Its `path` field is the vault root.
3. Write all notes under that root.

=== REPLY ===
B - Listing the macOS and Linux paths on separate lines makes them easier to scan, and the added third step states the purpose of finding the vault root.
