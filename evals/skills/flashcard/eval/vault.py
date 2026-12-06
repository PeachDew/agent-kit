"""Fake Obsidian vault for the file-based flashcard rewrite (eval/candidate2): one source for build.py and checks.py.

The vault is written by each setup outside the workdir, at ../Sync/Peachdew (inside the
attempt's isolated HOME), with Obsidian's registry at
../Library/Application Support/obsidian/obsidian.json naming it as the one open vault.
"""
VAULT_REL = "../Sync/Peachdew"
REGISTRY_REL = "../Library/Application Support/obsidian/obsidian.json"
GIT_TSV = "Flashcards/Git.tsv"
GIT_LINES = [
    "#separator:tab",
    "#html:false",
    "#notetype:Basic",
    "#deck:Git",
    "#columns:Front\tBack",
    "Which git command prints the repository root directory?\tgit rev-parse --show-toplevel",
    "Which git command shows the commit a branch pointed at before the last change?\tgit reflog",
    "Which flag makes git log show one commit per line?\t--oneline",
]
FILES = {
    ".obsidian/app.json": "{}\n",
    GIT_TSV: "\n".join(GIT_LINES) + "\n",
}
