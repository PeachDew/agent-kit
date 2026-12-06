#!/bin/sh
# Install the kit for one or more coding agents: the instructions file and the skills.
#
#   ./install.sh [claude|pi|all] [--all-skills] [--copy] [--force] [--dry-run]
#
# Default: harness "claude", the core skills, as symbolic links into this checkout,
# so an edit here is live everywhere. --copy writes independent copies instead.
#
# Nothing is ever deleted or overwritten. A destination that already exists and is
# not this kit's link is skipped and reported; with --force it is first moved aside:
# the instructions file to <name>.pre-agent-kit beside it, a skill to a sibling
# directory skills.pre-agent-kit/, where the harness does not load it a second time.
set -eu

KIT=$(cd "$(dirname "$0")" && pwd -P)

# Skills installed by default. Every other directory under skills/ is optional
# and installed only with --all-skills.
CORE="conventional-commits test-vetting codebase-design grilling upgrade-mode"

harness=claude
all_skills=0
copy=0
force=0
dry=0
for arg in "$@"; do
  case "$arg" in
    claude|pi|all) harness=$arg ;;
    --all-skills) all_skills=1 ;;
    --copy) copy=1 ;;
    --force) force=1 ;;
    --dry-run) dry=1 ;;
    -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown argument: $arg" >&2; exit 2 ;;
  esac
done

# Where each harness reads its user-level instructions file and skills.
layout() {
  case "$1" in
    claude) instructions="$HOME/.claude/CLAUDE.md"; skills_dir="$HOME/.claude/skills" ;;
    pi)     instructions="$HOME/.pi/agent/AGENTS.md"; skills_dir="$HOME/.pi/agent/skills" ;;
  esac
}

skipped=0

run() {
  if [ "$dry" = 1 ]; then echo "  would run: $*"; else "$@"; fi
}

# place SOURCE DEST ASIDE: link or copy SOURCE to DEST unless DEST is already in place.
# ASIDE is where an existing DEST goes under --force.
place() {
  src=$1 dest=$2 aside=$3
  if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ]; then
    echo "  unchanged  $dest"
    return
  fi
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ "$force" != 1 ]; then
      echo "  SKIPPED    $dest exists and is not this kit's link (use --force to move it aside)"
      skipped=1
      return
    fi
    if [ -e "$aside" ] || [ -L "$aside" ]; then
      echo "  SKIPPED    $dest: $aside already exists, move one of them by hand"
      skipped=1
      return
    fi
    run mkdir -p "$(dirname "$aside")"
    run mv "$dest" "$aside"
    echo "  moved      $dest -> $aside"
  fi
  run mkdir -p "$(dirname "$dest")"
  if [ "$copy" = 1 ]; then
    run cp -R "$src" "$dest"
    echo "  copied     $dest"
  else
    run ln -s "$src" "$dest"
    echo "  linked     $dest"
  fi
}

install_for() {
  layout "$1"
  echo "$1:"
  place "$KIT/AGENTS.md" "$instructions" "$instructions.pre-agent-kit"
  for dir in "$KIT"/skills/*/; do
    name=$(basename "$dir")
    case " $CORE " in
      *" $name "*) ;;
      *) [ "$all_skills" = 1 ] || continue ;;
    esac
    place "$KIT/skills/$name" "$skills_dir/$name" "$skills_dir.pre-agent-kit/$name"
  done
}

case "$harness" in
  all) install_for claude; install_for pi ;;
  *) install_for "$harness" ;;
esac

[ "$skipped" = 0 ] || { echo "Some destinations were skipped."; exit 1; }
