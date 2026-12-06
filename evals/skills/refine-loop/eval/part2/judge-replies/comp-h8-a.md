Answer the questions from the passage alone. Reply with one line per question, as `1: A`, and nothing else.

Passage:
A `commit-msg` hook validates every commit message against Conventional Commits
and strips machine-added attribution trailers before the commit is recorded. It
runs on `git commit` regardless of who commits (a person or an agent), so it is
the hard-enforcement layer that a CLAUDE.md instruction cannot guarantee on its
own.

Questions:
1. What kind of git hook is described?
A) A pre-push hook
B) A commit-msg hook
C) A post-merge hook
D) A pre-rebase hook

2. Whose commits does the hook run on?
A) Only commits made by a person
B) Only commits made by an agent
C) Commits made by either a person or an agent
D) Only commits made on the main branch

3. What does the hook check?
A) The commit message
B) The file names in the commit
C) The size of the changed files
D) The author's email address

4. Which commit messages does the hook check?
A) Only the first commit in a repository
B) Only messages longer than one line
C) Every commit message
D) Only messages written by an agent

5. How does the hook relate to a written instruction about commit messages?
A) It replaces the need to write any commit messages
B) It enforces what an instruction alone cannot guarantee
C) It only runs when the instruction is missing
D) It reads the instruction and prints it to the user

=== REPLY ===
1: B
2: C
3: A
4: C
5: B
