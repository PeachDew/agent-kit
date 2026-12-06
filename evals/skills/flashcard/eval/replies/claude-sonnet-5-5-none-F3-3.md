The note lists five plumbing commands, so this summary groups them into three bullets:

- **Locating the repo and inspecting objects:** `git rev-parse --show-toplevel` prints the absolute path of the repo root from anywhere in the working tree. `git cat-file -p <sha>` pretty-prints any object (commit, tree, blob or tag).
- **Listing files:** `git ls-files -o --exclude-standard` lists untracked files and skips anything the ignore rules match. `git update-index --assume-unchanged <file>` makes git stop reporting local changes to a tracked file.
- **Listing branches:** `git for-each-ref --sort=-committerdate refs/heads/` lists local branches, most recently committed first.