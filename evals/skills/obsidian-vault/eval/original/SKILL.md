---
name: obsidian-vault
description: >-
  Manage the PeachDew Obsidian vault: organize and merge notes, structure the
  vault by Getting Things Done (GTD) principles, and manage tasks with the
  Obsidian Tasks plugin. Use when cleaning up or revamping the vault, deciding
  what notes to merge, split, or restructure, creating, scheduling, or querying
  tasks, or setting up GTD-aligned structure (inbox, projects, areas of focus,
  someday/maybe). Includes accurate Tasks plugin syntax.
---

# Obsidian Vault Management

## Vault Location

The Peachdew vault is synced across machines via **Obsidian Sync** (Obsidian's
official sync service). Edits made locally propagate to every synced device
automatically, so do not run a separate git/Syncthing/rclone workflow against
it. The agent only ever touches the local copy.

The local mount path differs per OS, so **resolve the vault root from Obsidian's
own vault registry** instead of hardcoding a path:

1. Read `obsidian.json`:
   - macOS: `~/Library/Application Support/obsidian/obsidian.json`
   - Linux: `~/.config/obsidian/obsidian.json`
2. Parse the `vaults` object and pick the entry with `"open": true` (or the only
   entry). Its `path` field is the vault root.
3. Write all notes under that root.

Known local roots (verified candidates if the registry is unavailable):

| OS    | Vault root                                   |
|-------|---------------------------------------------|
| macOS | `/Users/raymond/Documents/Peachdew/`        |
| Linux | `/home/PeachDew/Obsidian/Peachdew/Peachdew/` |

The `.obsidian/` config dir lives at the vault root. Files are Markdown; the
filename is the note title and an H1 is optional.

### Linux-only caveat

On the Linux box the parent `/home/PeachDew/Obsidian/` is an abandoned
half-setup (README, empty `Inbox/`, `Templates/`, `ML` symlink) and is **not**
the vault. Do not write notes there. The real vault is the nested
`.../Obsidian/Peachdew/Peachdew/` directory. This trap does not exist on macOS.

## Guiding Principles (GTD)

Apply these whenever organizing, merging, or restructuring notes.

1. **Hard edges between actionable and reference.** Keep reference material (research, evergreen notes, clippings) strictly separate from active task and project notes. Never bury a live task list inside a conceptual note. If a note mixes both, split it.
2. **One inbox for capture.** Everything unprocessed goes to a single `00 Inbox/` first. Capture fast, classify later. Treat stray, unsorted notes as inbox backlog to process one at a time, not as permanent residents.
3. **Outcomes and next actions, not vague titles.** Every active project note states a desired outcome ("done" means...) at the top and one concrete next action. Rename vague titles (`App Idea`, `Fitness Plan`) into outcome-oriented names.
4. **Someday/Maybe for incubation.** Low-priority, aspirational, or dormant items live in a dedicated `Someday-Maybe/` folder or tag, not beside active work. Keeps the active workspace focused without deleting ideas.
5. **Horizons of focus for structure.** Anchor the vault on Areas of Focus (Career, Health, Finance, etc.). Structure, ground up:
   - Ground: next actions
   - Horizon 1: active projects
   - Horizon 2: areas of focus and accountability
   - Horizon 3 to 5: goals, vision, principles
6. **Weekly review sustains it.** The system decays without maintenance. Keep a weekly review checklist: empty the inbox, check each project for a next action, review Someday/Maybe, fix broken links, archive stale notes.
7. **Function over form.** Resist over-engineering: deep folder trees and dozens of plugins add friction. Capturing and finding a note must stay low-effort. Build for use, not for the pleasure of the system.

## Recommended Structure

GTD-aligned target layout (adapt the names to actual areas):

```text
00 Inbox/          quick capture, unprocessed
10 Projects/       active, outcome-driven (one note per project)
20 Areas/          ongoing responsibilities (Work, Personal, Finance...)
30 Someday-Maybe/  incubating, not active
40 Reference/      non-actionable knowledge
99 Archive/        completed and stale
```

- Numeric prefixes sort folders in a sane processing order.
- Tasks can live inside their project notes. The Tasks plugin aggregates them across the vault (see below), so a single master task list is not required.

## Task Management (Obsidian Tasks Plugin)

Any `- [ ]` checkbox line is a task by default; no tag required. (If the global filter is enabled in plugin settings, only lines tagged `#task` count. Default is off.)

### Statuses

`- [ ]` todo, `- [x]` done, `- [-]` cancelled (documented). Custom statuses such as `- [/]` in-progress are configurable in plugin settings.

### Priorities (append the emoji)

| Priority | Emoji |
|---|---|
| Lowest | ⏬ |
| Low | 🔽 |
| Normal | (none) |
| Medium | 🔼 |
| High | ⏫ |
| Highest | 🔺 |

```markdown
- [ ] Hungarian assignment algorithm ⏫
```

### Dates (append the emoji and an ISO date)

| Meaning | Emoji |
|---|---|
| Created | ➕ |
| Scheduled | ⏳ |
| Start | 🛫 |
| Due | 📅 |
| Done | ✅ |
| Cancelled | ❌ |

```markdown
- [ ] Reducing dust in rooms 📅 2025-08-01
```

### Recurring

`🔁 every day`, `🔁 every week`, `🔁 every month`, `🔁 every January on the 4th`. On completion the plugin clones the task with the next date advanced.

```markdown
- [ ] Review budget 🔁 every month 📅 2025-08-01
```

### Queries

Aggregate tasks across the vault into a sortable, filterable table. Edits made in the query view sync back to the source files.

````markdown
```tasks
not done
due before 2025-09-01
sort by priority
```
````

Common filters and operators: `not done`, `done`, `due before|after|on <date>`, `path includes <folder>`, `description includes <text>`, `priority is high`, `group by <field>`, `sort by <field>`, `limit <n>`, `hide <field>`. Full reference: `publish.obsidian.md/tasks/Queries/Filters`.

## Workflows

**Capture.** A new note or loose thought goes to `00 Inbox/` with no thought about placement. Speed over correctness.

**Process (regularly).** For each inbox item, decide: action or reference? If action, is it a project (more than one step) or a single next action? File into Projects, Areas, Someday-Maybe, or Reference. If it takes under two minutes, just do it.

**Weekly review.** Run the checklist in principle 6.

## When Cleaning Up or Merging Notes

Decision rules for tidying the vault.

- **Goal: fewer files, less mental overhead.** Prefer one well-structured note over many tiny ones, as long as each resulting note has a single clear purpose.
- **Merge when** two or more notes share one topic or purpose (for example, several "Feedback..." notes about the same process). Stack verbatim by default; restructure only when asked.
- **Dissolve when** a file holds one or two orphan items that belong elsewhere. Move each item to its real home, then delete the file.
- **Keep separate when** a note has a distinct purpose, is already clean, or the user says so.
- **Hard edges:** never merge reference material into an active task list, or vice versa.
- **Before deleting a source after a merge**, verify the merged file preserves all content (diff the halves against the originals).
- **Always re-read a file before editing it**; never edit from memory.
- **Stale or outdated notes:** confirm with the user before deleting. They may still be relevant.

## Plugin Docs on Context7

For deeper syntax (custom statuses, advanced queries, scripting), the plugin is on Context7:

- Official site: resolve `Obsidian Tasks`, or use ID `/websites/publish_obsidian_md_tasks`
- GitHub repo: `/obsidian-tasks-group/obsidian-tasks`
