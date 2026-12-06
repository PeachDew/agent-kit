Two versions of the same passage of technical writing follow. Which one reads better for a technical reader, judged on clarity (the meaning comes across on the first read) and naturalness (it sounds like a careful person wrote it)? Reply with one line: the letter A or B, a dash, and one sentence of reason.

Version A:
To run the check on every commit, install the hook described in
[reference/hook-setup.md](reference/hook-setup.md). When that hook rejects a
commit, the message is at fault: fix the message and commit again.

Version B:
To make validation automatic instead of on-demand, install a `commit-msg` hook
that runs this linter (and strips Claude attribution trailers) on every
`git commit`. Full setup, including a canonical script, per-repo install, and a
git template that covers future repos, is in
[reference/hook-setup.md](reference/hook-setup.md). Bypass a single commit with
`git commit --no-verify`.

=== REPLY ===
A - It states the action and how to handle a rejected commit in short, plain sentences, while B packs a parenthetical side-effect, a three-part list and a bypass flag into a dense paragraph that takes more than one read.
