#!/bin/sh
# SessionStart hook that loads agent-kit in a Claude Code cloud session.
#
# Cloud sessions do not read ~/.claude, so the kit installed on a local machine
# is absent there. Copy this file to <repo>/.claude/hooks/session-start.sh and
# register it in <repo>/.claude/settings.json (see README, "Cloud sessions").
#
# On a local machine it does nothing: CLAUDE_CODE_REMOTE is "true" only in the
# cloud. It uses an agent-kit checkout beside the repository or in $HOME, and
# otherwise clones the public repository. Plain stdout from a SessionStart hook
# is added to the agent's context, so the working agreement is printed last.
# It always exits 0: a failure to load the kit is reported, not fatal.

[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0

KIT=""
for dir in "${CLAUDE_PROJECT_DIR:-.}/../agent-kit" "$HOME/agent-kit"; do
  if [ -x "$dir/install.sh" ]; then KIT=$(cd "$dir" && pwd -P); break; fi
done

if [ -z "$KIT" ]; then
  KIT="$HOME/agent-kit"
  if ! git clone --quiet --depth 1 https://github.com/PeachDew/agent-kit.git "$KIT" >/dev/null 2>&1; then
    echo "agent-kit: not found and could not be cloned, so its skills and working agreement are not loaded."
    exit 0
  fi
fi

if ! "$KIT/install.sh" claude --all-skills >/dev/null 2>&1; then
  echo "agent-kit: install.sh skipped some destinations; run it by hand from $KIT to see which."
fi

echo "agent-kit loaded from $KIT: skills installed under ~/.claude/skills. Its working agreement (AGENTS.md) follows and applies to all work in this session."
echo
cat "$KIT/AGENTS.md"
exit 0
