---
name: obsidian-vault
description: >-
  Manage the PeachDew Obsidian vault: organize and merge notes, structure the
  vault by Getting Things Done (GTD) principles, and manage tasks with the
  Obsidian Tasks plugin. Use when cleaning up or revamping the vault, deciding
  what notes to merge, split, or restructure, creating, scheduling, or querying
  tasks, or setting up GTD-aligned structure (inbox, projects, areas of focus,
  someday/maybe).
---

# Obsidian vault

## Finding the vault

The vault syncs across machines through Obsidian Sync, so edit the local copy only and run no other sync against it. Its path differs per machine. Resolve it from Obsidian's own registry:

1. Read `obsidian.json`: `~/Library/Application Support/obsidian/obsidian.json` on macOS, `~/.config/obsidian/obsidian.json` on Linux.
2. In its `vaults` object, take the entry with `"open": true` (or the only entry). Its `path` is the vault root.

If the registry is missing or lists no vault, ask the user for the path. Do not guess one. Confirm the root before writing: it contains `.obsidian/`. A parent folder that only holds the vault is not the vault, even when it has its own `Inbox/` or `Templates/`.

Files are Markdown. The filename is the note title.

## Layout

```text
00 Inbox/          quick capture, unprocessed
10 Projects/       active, one note per project
20 Areas/          ongoing responsibilities (Work, Personal, Finance...)
30 Someday-Maybe/  incubating, not active
40 Reference/      knowledge that needs no action
99 Archive/        completed and stale
```

- Keep actionable and reference material apart. A note that mixes a live task list with reference content is split.
- New and unsorted notes go to `00 Inbox/` first. Processing an inbox item means deciding: action or reference; if action, a project (more than one step) or a single next action; then filing it.
- A project note states its outcome ("done means...") at the top and one concrete next action. Rename a vague title (`App Idea`) to the outcome.
- Dormant or aspirational items go to `30 Someday-Maybe/`, not beside active work.
- Prefer a shallow structure. Do not add folders or plugins the user did not ask for.
- Weekly review: empty the inbox, check each project has a next action, review Someday-Maybe, fix broken links, archive stale notes.

## Tasks

Tasks use the Obsidian Tasks plugin's emoji format and live in their project note, for example `- [ ] Review budget ⏫ 📅 2025-08-01 🔁 every month`. A `tasks` code block queries them across the vault, so no master task list is needed. For syntax beyond priority, due date, and recurrence, look it up in the plugin's documentation (`publish.obsidian.md/tasks`) instead of guessing.

## Cleaning up and merging

- Aim for fewer files, each with one clear purpose.
- Merge notes that share one topic or purpose. Stack their text verbatim; restructure only when asked.
- Dissolve a file that holds one or two orphan items: move each item to where it belongs, then delete the file.
- Keep a note separate when it has a distinct purpose, is already clean, or the user says so.
- Never merge reference material into an active task list, or the reverse.
- Before deleting a source after a merge, check that the merged file holds all of its content.
- Stale or outdated notes: name them and confirm with the user before deleting. They may still matter.
