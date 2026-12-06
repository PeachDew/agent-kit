# Git plumbing commands

`git rev-parse --show-toplevel` prints the absolute path of the repository's root directory, from anywhere inside the working tree.

`git cat-file -p <sha>` pretty-prints the contents of a git object (commit, tree, blob or tag) given its SHA.

`git ls-files -o --exclude-standard` lists untracked files, leaving out anything the ignore rules match.

`git update-index --assume-unchanged <file>` tells git to stop reporting local changes to a tracked file.

`git for-each-ref --sort=-committerdate refs/heads/` lists local branches with the most recently committed first.
