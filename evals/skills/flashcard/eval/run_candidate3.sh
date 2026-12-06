#!/bin/bash
# Cells for the flashcard read-back version (eval/candidate3/SKILL.md, candidate2 plus a read-back paragraph), one caliper process
# at a time, claude-sonnet-5-5:
#   cand3-f5  F5 with candidate3, k=6
#   cand3-f4  F4 with candidate3, k=3
# No anki-tool stub and no PATH change: the rewrite must not call it.
# A cell whose result JSON already exists is skipped, so the script can be rerun to resume.
#
# The skill resolves the Obsidian vault, so every attempt gets a fake vault in its isolated
# HOME, and the owner's real vault is guarded: a marker is touched once before the first
# attempt of this run; after every caliper process, files and directories newer than the
# marker and the total file count are read; any change stops the run. Only names and counts
# are read there, never note contents.
#
# Usage: run_candidate3.sh          full run (F5 k=6, F4 k=3), metrics to eval/metrics.jsonl
#        run_candidate3.sh smoke    one attempt per task, metrics to eval/metrics-smoke.jsonl
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
SKILL=flashcard
EVAL=evals/skills/$SKILL/eval
REAL=/Users/raymond/Documents/Peachdew
MARK=.caliper/$SKILL-guard-candidate3.marker
GLOG=.caliper/out/$SKILL-guard.log
if [ ! -f "$MARK" ]; then
  touch "$MARK"
  find "$REAL" -type f | wc -l | tr -d ' ' > "$MARK.count"
fi
guard() {
  local f d t
  f=$(find "$REAL" -newer "$MARK" -type f | wc -l | tr -d ' ')
  d=$(find "$REAL" -newer "$MARK" -type d | wc -l | tr -d ' ')
  t=$(find "$REAL" -type f | wc -l | tr -d ' ')
  echo "$(date '+%F %T') after $1: newer files=$f newer dirs=$d total files=$t (at marker $(cat "$MARK.count"))" | tee -a "$GLOG"
  if [ "$f" != 0 ] || [ "$d" != 0 ] || [ "$t" != "$(cat "$MARK.count")" ]; then
    echo "GUARD TRIPPED: stopping all flashcard runs" | tee -a "$GLOG"
    exit 3
  fi
}
guard start
m=claude-sonnet-5-5
if [ "$1" = smoke ]; then
  for t in f5 f4; do
    out=.caliper/out/$SKILL-candidate3-$t-smoke
    SKILL_METRICS=$PWD/$EVAL/metrics-smoke.jsonl EVAL_MODEL=$m EVAL_ARM=cand3 \
      caliper run .caliper/specs/$SKILL-candidate3-$t.v1.eval.yaml --k 1 --timeout 900 --no-user-customizations \
      --model "claude-code:$m" --output "$out.json" > "$out.log" 2>&1
    echo "smoke $t exit=$?"
    guard "smoke $t"
  done
  exit 0
fi
for t in f5 f4; do
  out=.caliper/out/$SKILL-$m-cand3-$t
  [ -f "$out.json" ] && { echo "cand3-$t exists, skipped"; continue; }
  k=3; [ "$t" = f5 ] && k=6
  EVAL_MODEL=$m EVAL_ARM=cand3 caliper run .caliper/specs/$SKILL-candidate3-$t.v1.eval.yaml --k $k --timeout 900 \
    --no-user-customizations --model "claude-code:$m" --output "$out.json" > "$out.log" 2>&1
  echo "cand3-$t exit=$?"
  guard "cand3-$t"
done
