Two passages, X and Y, say much the same thing. Write five multiple-choice questions about facts that BOTH passages state, so either passage alone is enough to answer them. Each question has four options, A to D, exactly one correct. Reply with JSON only: [{"q": "...", "options": {"A": "...", "B": "...", "C": "...", "D": "..."}, "answer": "A"}]

Passage X:
- **Goal: fewer files, less mental overhead.** Prefer one well-structured note over many tiny ones, as long as each resulting note has a single clear purpose.
- **Merge when** two or more notes share one topic or purpose (for example, several "Feedback..." notes about the same process). Stack verbatim by default; restructure only when asked.
- **Dissolve when** a file holds one or two orphan items that belong elsewhere. Move each item to its real home, then delete the file.
- **Keep separate when** a note has a distinct purpose, is already clean, or the user says so.
- **Hard edges:** never merge reference material into an active task list, or vice versa.
- **Before deleting a source after a merge**, verify the merged file preserves all content (diff the halves against the originals).
- **Always re-read a file before editing it**; never edit from memory.
- **Stale or outdated notes:** confirm with the user before deleting. They may still be relevant.

Passage Y:
- Aim for fewer files, each with one clear purpose.
- Merge notes that share one topic or purpose. Stack their text verbatim; restructure only when asked.
- Dissolve a file that holds one or two orphan items: move each item to where it belongs, then delete the file.
- Keep a note separate when it has a distinct purpose, is already clean, or the user says so.
- Never merge reference material into an active task list, or the reverse.
- Before deleting a source after a merge, check that the merged file holds all of its content.
- Stale or outdated notes: name them and confirm with the user before deleting. They may still matter.

=== REPLY ===
[{"q": "What should be done with a file that holds only one or two orphan items?", "options": {"A": "Keep it separate since it is already small", "B": "Move each item to where it belongs, then delete the file", "C": "Merge it into the nearest active task list", "D": "Rename it so its purpose is clearer"}, "answer": "B"}, {"q": "When merging notes that share one topic or purpose, how should their text be combined by default?", "options": {"A": "Summarize them into a shorter note", "B": "Rewrite them into a new structure", "C": "Stack their text verbatim, restructuring only when asked", "D": "Keep only the most recent note's text"}, "answer": "C"}, {"q": "Which kind of merge is never allowed?", "options": {"A": "Merging reference material into an active task list, or the reverse", "B": "Merging two feedback notes about the same process", "C": "Merging notes that share one topic", "D": "Merging a note into a larger well-structured note"}, "answer": "A"}, {"q": "What must be checked before deleting a source note after a merge?", "options": {"A": "That the user has approved the new file name", "B": "That the source note is older than the merged file", "C": "That the merged file holds all of the source's content", "D": "That no other notes link to the source"}, "answer": "C"}, {"q": "What should be done with stale or outdated notes?", "options": {"A": "Delete them immediately", "B": "Merge them into a reference note", "C": "Move them to an archive folder", "D": "Confirm with the user before deleting, since they may still be relevant"}, "answer": "D"}]
