---
name: obsidian-vault
description: >-
  Manage the PeachDew Obsidian vault: organize and merge notes, structure the
  vault by Getting Things Done (GTD) principles, and manage tasks with the
  Obsidian Tasks plugin. Use when cleaning up or revamping the vault, deciding
  what notes to merge, split, or restructure, creating, scheduling, or querying
  tasks, or setting up GTD-aligned structure (inbox, projects, reference,
  archive).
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
00 Inbox/      quick digital capture, unprocessed; new notes are created here
10 Projects/   one note per thing being worked on
40 Reference/  everything kept but not acted on
99 Archive/    finished or dead
```

The vault root holds no notes. The layout is deliberately minimal: the user adds structure only when they feel its absence, so do not add folders, templates, or plugins they did not ask for. `Areas`, `Someday-Maybe`, and a people folder were considered and deferred; ongoing responsibilities and dormant ideas go in `40 Reference/` until the user asks for more.

The vault is one half of a two-part system. A paper notebook takes handwritten capture during the day (dated pages, a margin mark on anything that must outlive the day). The vault holds what must be found again. Two habits connect them:

- Capture goes to the notebook or to `00 Inbox/`, nowhere else, and is not sorted at capture time.
- An end-of-day pass moves marked paper items and inbox notes into a project or reference note, or deletes them. On Fridays the pass also checks that each project has a next step.

A project note has two parts and no template:

```markdown
- [ ] next step
- [ ] Waiting: who, what

## Log
- 2026-12-14: what happened, what was decided and why
```

- Open tasks sit at the top. Something the user is waiting on is a task that starts with `Waiting:`.
- The log takes meeting notes and decisions alike, newest first. An entry transferred from paper carries the date of the paper page, not the date it was typed.
- A project note may also open with a `**Done means:**` line. Rename a vague title (`App Idea`) to the outcome.
- Keep actionable and reference material apart: no live task list in `40 Reference/`.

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
