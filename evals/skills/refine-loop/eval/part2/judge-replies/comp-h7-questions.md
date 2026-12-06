Two passages, X and Y, say much the same thing. Write five multiple-choice questions about facts that BOTH passages state, so either passage alone is enough to answer them. Each question has four options, A to D, exactly one correct. Reply with JSON only: [{"q": "...", "options": {"A": "...", "B": "...", "C": "...", "D": "..."}, "answer": "A"}]

Passage X:
To make validation automatic instead of on-demand, install a `commit-msg` hook
that runs this linter (and strips Claude attribution trailers) on every
`git commit`. Full setup, including a canonical script, per-repo install, and a
git template that covers future repos, is in
[reference/hook-setup.md](reference/hook-setup.md). Bypass a single commit with
`git commit --no-verify`.

Passage Y:
To run the check on every commit, install the hook described in
[reference/hook-setup.md](reference/hook-setup.md). When that hook rejects a
commit, the message is at fault: fix the message and commit again.

=== REPLY ===
[{"q": "Which file describes how to set up the hook?", "options": {"A": "reference/commit-setup.md", "B": "reference/hook-setup.md", "C": "docs/hooks.md", "D": "reference/linter-config.md"}, "answer": "B"}, {"q": "How often does the installed hook run the check?", "options": {"A": "Only when run manually", "B": "Once per push", "C": "On every commit", "D": "Once per day"}, "answer": "C"}, {"q": "What do you install to make the check run automatically?", "options": {"A": "A CI pipeline", "B": "A browser extension", "C": "A hook", "D": "A cron job"}, "answer": "C"}, {"q": "In which directory is the hook setup document located?", "options": {"A": "reference", "B": "scripts", "C": "docs", "D": ".github"}, "answer": "A"}, {"q": "Which version-control action triggers the hook?", "options": {"A": "git push", "B": "git commit", "C": "git pull", "D": "git merge"}, "answer": "B"}]
