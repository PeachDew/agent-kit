Two versions of the same passage of technical writing follow. Which one reads better for a technical reader, judged on clarity (the meaning comes across on the first read) and naturalness (it sounds like a careful person wrote it)? Reply with one line: the letter A or B, a dash, and one sentence of reason.

Version A:
`scripts/commit-msg` is a git `commit-msg` hook. It runs `lint-commit.sh` on
each new message and rejects the commit when the message does not follow the
format. It runs whoever commits, a person or an agent, so it enforces what an
instruction can only ask for.

Version B:
A `commit-msg` hook validates every commit message against Conventional Commits
and strips machine-added attribution trailers before the commit is recorded. It
runs on `git commit` regardless of who commits (a person or an agent), so it is
the hard-enforcement layer that a CLAUDE.md instruction cannot guarantee on its
own.

=== REPLY ===
B - It says concretely what the hook checks (Conventional Commits) and does (strips attribution trailers), while A leaves "the format" undefined and "It runs whoever commits" reads awkwardly on first pass.
