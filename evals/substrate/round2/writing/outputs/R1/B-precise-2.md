Yes, but the push afterward has to be a force push, and whether that's safe depends on who else uses the branch.

Rebasing replaces your commits with new ones that have different hashes. The remote still has the old ones, so a plain `git push` is rejected as non-fast-forward. You have to overwrite the remote branch:

```
git rebase main
git push --force-with-lease
```

Use `--force-with-lease` rather than `--force`: it refuses to push if the remote branch has commits you haven't fetched, so you can't silently wipe out someone else's push.

- **Only you use the branch** (a typical feature branch or PR branch): rebasing is fine and common.
- **Others have pulled it or based work on it**: avoid it, or coordinate first. Their local history will diverge from the rewritten remote, and they will need to recover with `git pull --rebase` or `git reset --hard origin/<branch>`. If they do a plain pull, the old commits get merged back in as duplicates.
- **Shared long-lived branches** (`main`, `develop`, release branches): don't rebase them. They are often protected against force pushes anyway.

On an open pull request, a force push can detach review comments from the lines they referred to and makes it harder for reviewers to see what changed since their last look. Some teams prefer you add commits during review and squash at merge.