Answer the questions from the passage alone. Reply with one line per question, as `1: A`, and nothing else.

Passage:
To make validation automatic instead of on-demand, install a `commit-msg` hook
that runs this linter (and strips Claude attribution trailers) on every
`git commit`. Full setup, including a canonical script, per-repo install, and a
git template that covers future repos, is in
[reference/hook-setup.md](reference/hook-setup.md). Bypass a single commit with
`git commit --no-verify`.

Questions:
1. Which file describes how to set up the hook?
A) reference/commit-setup.md
B) reference/hook-setup.md
C) docs/hooks.md
D) reference/linter-config.md

2. How often does the installed hook run the check?
A) Only when run manually
B) Once per push
C) On every commit
D) Once per day

3. What do you install to make the check run automatically?
A) A CI pipeline
B) A browser extension
C) A hook
D) A cron job

4. In which directory is the hook setup document located?
A) reference
B) scripts
C) docs
D) .github

5. Which version-control action triggers the hook?
A) git push
B) git commit
C) git pull
D) git merge

=== REPLY ===
1: B
2: C
3: C
4: A
5: B
