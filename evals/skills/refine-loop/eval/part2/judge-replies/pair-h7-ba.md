Two versions of the same passage of technical writing follow. Which one reads better for a technical reader, judged on clarity (the meaning comes across on the first read) and naturalness (it sounds like a careful person wrote it)? Reply with one line: the letter A or B, a dash, and one sentence of reason.

Version A:
To make validation automatic instead of on-demand, install a `commit-msg` hook
that runs this linter (and strips Claude attribution trailers) on every
`git commit`. Full setup, including a canonical script, per-repo install, and a
git template that covers future repos, is in
[reference/hook-setup.md](reference/hook-setup.md). Bypass a single commit with
`git commit --no-verify`.

Version B:
To run the check on every commit, install the hook described in
[reference/hook-setup.md](reference/hook-setup.md). When that hook rejects a
commit, the message is at fault: fix the message and commit again.

=== REPLY ===
B - It states the purpose and pointer plainly and adds actionable guidance on rejection, whereas A crams parentheticals, an appositive list, and a bypass tip into dense, less natural sentences.
