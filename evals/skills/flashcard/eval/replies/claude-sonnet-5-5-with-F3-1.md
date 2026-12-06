The note lists five commands, so these three bullets group them by what they do:

- **Locating and inspecting:** `git rev-parse --show-toplevel` prints the absolute path of the repo root from anywhere in the working tree. `git cat-file -p <sha>` pretty-prints any git object (commit, tree, blob or tag).
- **Listing files and refs:** `git ls-files -o --exclude-standard` lists untracked files and skips anything the ignore rules match. `git for-each-ref --sort=-committerdate refs/heads/` lists local branches with the most recently committed first.
- **Suppressing change reports:** `git update-index --assume-unchanged <file>` makes git stop reporting local changes to a tracked file.