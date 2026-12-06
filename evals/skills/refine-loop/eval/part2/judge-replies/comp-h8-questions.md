Two passages, X and Y, say much the same thing. Write five multiple-choice questions about facts that BOTH passages state, so either passage alone is enough to answer them. Each question has four options, A to D, exactly one correct. Reply with JSON only: [{"q": "...", "options": {"A": "...", "B": "...", "C": "...", "D": "..."}, "answer": "A"}]

Passage X:
A `commit-msg` hook validates every commit message against Conventional Commits
and strips machine-added attribution trailers before the commit is recorded. It
runs on `git commit` regardless of who commits (a person or an agent), so it is
the hard-enforcement layer that a CLAUDE.md instruction cannot guarantee on its
own.

Passage Y:
`scripts/commit-msg` is a git `commit-msg` hook. It runs `lint-commit.sh` on
each new message and rejects the commit when the message does not follow the
format. It runs whoever commits, a person or an agent, so it enforces what an
instruction can only ask for.

=== REPLY ===
[{"q": "What kind of git hook is described?", "options": {"A": "A pre-push hook", "B": "A commit-msg hook", "C": "A post-merge hook", "D": "A pre-rebase hook"}, "answer": "B"}, {"q": "Whose commits does the hook run on?", "options": {"A": "Only commits made by a person", "B": "Only commits made by an agent", "C": "Commits made by either a person or an agent", "D": "Only commits made on the main branch"}, "answer": "C"}, {"q": "What does the hook check?", "options": {"A": "The commit message", "B": "The file names in the commit", "C": "The size of the changed files", "D": "The author's email address"}, "answer": "A"}, {"q": "Which commit messages does the hook check?", "options": {"A": "Only the first commit in a repository", "B": "Only messages longer than one line", "C": "Every commit message", "D": "Only messages written by an agent"}, "answer": "C"}, {"q": "How does the hook relate to a written instruction about commit messages?", "options": {"A": "It replaces the need to write any commit messages", "B": "It enforces what an instruction alone cannot guarantee", "C": "It only runs when the instruction is missing", "D": "It reads the instruction and prints it to the user"}, "answer": "B"}]
